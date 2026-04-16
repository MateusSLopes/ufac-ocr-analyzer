import os
from pdf2image import convert_from_path
import pytesseract
from sqlalchemy.orm import Session
from app.models.document import Document

def process_document_ocr(db: Session, document_id: int, file_path: str):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        return
        
    try:
        doc.status = "PROCESSANDO"
        db.commit()

        images = convert_from_path(file_path)

        # Aponta para o nosso tessdata local (onde baixaremos a base do Português)
        tessdata_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'tessdata')
        if os.path.exists(tessdata_dir):
            os.environ['TESSDATA_PREFIX'] = tessdata_dir

        extracted_text = ""
        for i, image in enumerate(images):
            text = pytesseract.image_to_string(image, lang='por')
            extracted_text += f"\n--- Pagina {i+1} ---\n{text}"
            
        doc.extracted_text = extracted_text.strip()
        doc.status = "CONCLUIDO"
        db.commit() # Commit inicial das flags do documento
        
        # Chama o analisador para varrer o texto extraído, criar a Analysis e calcular as disciplinas pendentes
        from app.services.transcript_parser import parse_and_analyze_transcript
        parse_and_analyze_transcript(db, doc.id, doc.extracted_text)
        
    except Exception as e:
        doc.status = "ERRO"
        doc.error_message = str(e)
        
    finally:
        db.commit()
        
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as delete_error:
                print(f"Failed to delete temp file {file_path}: {delete_error}")
