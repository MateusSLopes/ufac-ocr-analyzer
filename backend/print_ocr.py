import os
from pdf2image import convert_from_path
import pytesseract

def extract_and_print_text(file_path: str):
    """
    Roda a engine de OCR exatamente da mesma forma que a API configurada vai fazer
    e printa na tela para que possamos analisar os retornos de quebras de linha e estrutura.
    """
    if not os.path.exists(file_path):
        print(f"Erro: Arquivo '{file_path}' nao encontrado.")
        return

    # Apontando para o tessdata baixado na nossa pasta local
    tessdata_dir = os.path.join(os.path.dirname(__file__), 'tessdata')
    os.environ['TESSDATA_PREFIX'] = tessdata_dir

    print("Iniciando coversão do PDF... (Pode demorar um pouco se o PDF for grande)")
    
    try:
        images = convert_from_path(file_path)
        
        extracted_text = ""
        for i, image in enumerate(images):
            # Usando lang='por' como configurado na nossa Rota original
            text = pytesseract.image_to_string(image, lang='por')
            extracted_text += f"\n--- Pagina {i+1} ---\n{text}"
            
        print("\n\n====== TEXTO BRUTO EXTRAIDO (OCR) ======\n")
        print(extracted_text.strip())
        print("\n========================================")
        
    except Exception as e:
        print("Erro durante o processamento do OCR:", e)

if __name__ == "__main__":
    pdf_file = r"C:\Users\mateu\Documentos\ufac-ocr-analyzer\historicoEscolarCRAprovados.pdf"
    
    extract_and_print_text(pdf_file)
