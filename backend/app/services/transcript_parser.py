import re
from sqlalchemy.orm import Session
from app.models.analysis import Analysis, PendingDiscipline
from app.models.course import Course
from app.models.discipline import Discipline

def parse_and_analyze_transcript(db: Session, document_id: int, extracted_text: str):
    matricula_match = re.search(r"Matr[ií]cula:\s*(\d+)", extracted_text, re.IGNORECASE)
    # Extrai o curso desconsiderando um possível ID numérico na frente (ex: "30 - ")
    course_match = re.search(r"Curso:\s*(?:\d+\s*-\s*)?(.+)", extracted_text, re.IGNORECASE)
    student_match = re.search(r"Nome Aluno:\s*(.+)", extracted_text, re.IGNORECASE)
    
    obrig_match = re.search(r"Disciplinas\s+Obrigat[oó]rias\s+(\d+)\s*/\s*(\d+)\s+(\d+)\s*/\s*(\d+)", extracted_text, re.IGNORECASE)
    
    matricula = matricula_match.group(1) if matricula_match else "Desconhecida"
    student_name = student_match.group(1).strip() if student_match else "Desconhecido"
    
    course_name_raw = course_match.group(1).strip() if course_match else "Desconhecido"
    # Pegar o nome do curso parando onde começa o acúmulo de espaços duplos
    course_name_clean = re.split(r'\s{2,}|\t', course_name_raw)[0]
    
    req_hours = int(obrig_match.group(1)) if obrig_match else 0
    ful_hours = int(obrig_match.group(2)) if obrig_match else 0
    req_cred = int(obrig_match.group(3)) if obrig_match else 0
    ful_cred = int(obrig_match.group(4)) if obrig_match else 0

    analysis = Analysis(
        document_id=document_id,
        matricula=matricula,
        student_name=student_name,
        course_name=course_name_clean,
        required_credits=req_cred,
        fulfilled_credits=ful_cred,
        required_hours=req_hours,
        fulfilled_hours=ful_hours
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    discipline_pattern = re.compile(r"^([A-Z0-9]+)\s+(.*?)\s+(?:[\d,\.\sI\|]+)?\s*(Aprovado|.*[Aa]provado.*)", re.IGNORECASE)
    
    approved_disciplines_codes = set()
    approved_disciplines_names = []
    for line in extracted_text.split('\n'):
        match = discipline_pattern.search(line.strip())
        if match:
            code = match.group(1).upper()
            name = match.group(2).upper()
            status = match.group(3).upper()
            if "APROVADO" in status or "APR" in status:
                # Troca O por 0, Q por 0, Z por 2, I por 1. Tirando o S que conflita com CCJSA!
                clean_code = code.replace("O", "0").replace("Q", "0").replace("Z", "2").replace("I", "1")
                
                # Exceção para "Pesquisa Operacional"
                if "0220" in clean_code: 
                    clean_code = clean_code.replace("0220", "020")
                    
                # Padronizando: OCR lendo zeros demais (CCETO086 -> CCET0086 -> CCET086) 
                # e também previne truncar o que é (CCET007 -> vira CCET007 certinho de novo)
                m_code = re.match(r"^([A-Z]+)0*(\d+)$", clean_code)
                if m_code:
                    clean_code = m_code.group(1) + m_code.group(2).zfill(3)
                
                approved_disciplines_codes.add(clean_code)
                approved_disciplines_names.append(name)
                
    db_course = db.query(Course).filter(Course.name.ilike(f"%{course_name_clean}%")).first()
    pending_items = []
    
    if db_course:
        course_disciplines = db.query(Discipline).filter(Discipline.course_id == db_course.id).all()
        for disc in course_disciplines:
            disc_code = getattr(disc, 'code', '').upper()
            disc_name = disc.name.upper()
            
            if disc_code in approved_disciplines_codes:
                continue
                
            name_matched = False
            for app_name in approved_disciplines_names:
                keywords = [k for k in disc_name.split() if len(k) >= 3][:3]
                if all(kw in app_name for kw in keywords):
                    name_matched = True
                    break
                    
            if not name_matched:
                pending_items.append(PendingDiscipline(analysis_id=analysis.id, discipline_name=f"{disc_code} - {disc.name}"))
    else:
        for line in extracted_text.split('\n'):
            if "Reprovado" in line or "REP" in line.upper():
                pending_items.append(PendingDiscipline(analysis_id=analysis.id, discipline_name=f"[Dependência] {line[:30]}"))

    if pending_items:
        db.add_all(pending_items)
        db.commit()
