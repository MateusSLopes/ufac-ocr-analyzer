import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.db.session import SessionLocal, engine
from app.db.base import Base
from app.models.course import Course
from app.models.discipline import Discipline

def init_db():
    print("Inicializando as tabelas do banco...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        course_name = "Bacharelado em Sistemas de Informação"
        course = db.query(Course).filter(Course.name == course_name).first()
        
        if not course:
            print(f"Criando curso: {course_name}")
            course = Course(name=course_name, code="30")
            db.add(course)
            db.commit()
            db.refresh(course)
        else:
            print(f"Curso {course_name} já existe. (ID: {course.id})")
            
        raw_data = """1\tCCET186\tIntrodução à Informática
1\tCCET095\tMatemática Discreta
1\tCCET010\tLógica para Computação
1\tCCJSA133\tAdministração
1\tCCET080\tÁlgebra Linear
1\tCCET059\tGeometria Analítica para Educação Básica
1\tCELA088\tInglês Técnico
1\tCELA465\tLeitura e Produção de Textos Técnicos
2\tCCET007\tTópicos de Cálculo I
2\tCCET005\tAlgoritmos e Linguagem de Programação
2\tCCET090\tTeoria Geral de Sistemas
2\tCCET105\tIntrodução à Pequisa em Sistemas de Informação
2\tCCJSA134\tComportamento Organizacional
3\tCCET114\tLinguagem de Programação I
3\tCCET178\tArquitetura e Organizaçao de Computador
3\tCCJSA136\tEconomia e Finanças
3\tCCET143\tFundamentos de Sistemas de Informação
3\tCCJSA143\tMarketing
3\tCCET028\tTópicos de Cálculo II
4\tCCJSA138\tOrganização, Sistemas e Métodos
4\tCCET115\tLinguagem de Programação II
4\tCCET130\tEstrutura de Dados
4\tCCET182\tSistemas Operacionais
4\tCCET192\tEstatística Computacional
4\tCCET202\tSistemas de Apoio à Decisão
4\tCFCH243\tPsicologia Aplicada
4\tCCET197\tInformática e Sociedade
5\tCCET023\tBanco de Dados I
5\tCCET020\tPesquisa Operacional
5\tCCET025\tComunicação e Redes de Computadores
5\tCCET035\tFundamentos da Computação
5\tCCET036\tTópicos Especiais em Sistemas de Informação I
5\tCCJSA129\tContabilidade e Custos
6\tCFCH087\tSociologia
6\tCCET206\tProdução e Operações Logísticas
6\tCCET208\tProjetos de Sistemas de Informação
6\tCCET213\tRedes de Computadores
6\tCCET209\tGerência de Projetos
6\tCCET204\tEngenharia de Software I
6\tCCET050\tTópicos Especiais em Sistemas de Informação II
6\tCCET212\tBanco de Dados II
7\tCCET086\tSistemas Distribuídos
7\tCCET207\tEngenharia de Software II
7\tCCET214\tInterface Homem Máquina
7\tCCET217\tPlanos de Negócios em Informática
7\tCCET219\tIntrodução à Inteligência Artificial
7\tCCET175\tEstágio Supervisionado
7\tCCET177\tTrabalho de Conclusão de Curso - TCC I
7\tCCET106\tÉtica e Legislação Aplicada à Informática
8\tCCET183\tGestão da Informação
8\tCCET189\tSegurança e Auditoria de Sistemas
8\tCCET201\tSistemas Multimídia
8\tCCET222\tGerência de Redes
8\tCCET179\tTrabalho de Conclusão de Curso - TCC II
8\tCCJSA139\tEmpreendedorismo
8\tCCET121\tRelatório de Estágio"""

        added = 0
        for line in raw_data.split('\n'):
            line = line.strip()
            if not line:
                continue
            
            semestre_str, codigo, nome = line.split('\t')
            
            disc = db.query(Discipline).filter(Discipline.code == codigo).first()
            if not disc:
                disc = Discipline(
                    name=nome,
                    code=codigo,
                    semestre=int(semestre_str),
                    course_id=course.id,
                    carga_horaria=60
                )
                db.add(disc)
                added += 1
                
        db.commit()
        print(f"Processo finalizado! {added} novas disciplinas foram adicionadas no banco.")
        
    except Exception as e:
        print(f"Ocorreu um erro: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
