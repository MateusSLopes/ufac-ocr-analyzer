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
        # Atualiza status para indicativo na API
        doc.status = "PROCESSANDO"
        db.commit()

        # O path do poppler talvez precise ser passado em kwargs dependendo da maquina:
        # imagens = convert_from_path(file_path, poppler_path=r'C:\Program Files\poppler-...\bin')
        # Aqui deixamos default, pois se estiver no PATH do Windows, funciona.
        images = convert_from_path(file_path)

        extracted_text = ""
        for i, image in enumerate(images):
            text = pytesseract.image_to_string(image, lang='por')
            extracted_text += f"\n--- Pagina {i+1} ---\n{text}"
            
        doc.extracted_text = extracted_text.strip()
        doc.status = "CONCLUIDO"
        
    except Exception as e:
        doc.status = "ERRO"
        doc.error_message = str(e)
        
    finally:
        db.commit()
        
        # Limpar arquivo temporario
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as delete_error:
                print(f"Failed to delete temp file {file_path}: {delete_error}")
