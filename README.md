# Analisador Inteligente de Histórico Escolar (UFAC)

Este projeto é uma API em Python/FastAPI construída para automatizar a leitura, extração e análise de históricos escolares em formato PDF. Este repositório foca em resolver a fricção no processo acadêmico cruzando as informações extraídas via OCR com a grade curricular base para diagnosticar pendências.

## Funcionalidades

* **OCR Inteligente e Tolerante a Falhas:** Extração dos dados do PDF mapeando e normalizando falhas comuns de leitura do Tesseract (ex: trocar 0 por letras).
* **Parser de Histórico:** Reconhece Nome, Matrícula, Curso Atual e lista de disciplinas Aprovadas com cruzamento via código UFAC.
* **Banco de Dados:** Persistência no PostgreSQL para acesso rápido às disciplinas dos Cursos.
* **Sistema de Dependências:** Avalia os créditos feitos, disciplinas trancadas ou não cursadas, e retorna de forma transparente o que falta cursar.
* **Background Tasks:** O OCR é disparado assincronamente assim que o documento é submetido, sem prender a thread da API principal.

## Tecnologias e Stack

* **Backend:** Python 3, FastAPI, Uvicorn (ASGI)
* **Banco de Dados:** PostgreSQL e SQLAlchemy (ORM)
* **Extração PDF/OCR:** PyTesseract e pdf2image

## Como Rodar o Projeto

### Pré-requisitos
* Python 3.9+ e Pip instalados.
* Servidor PostgreSQL local rodando (`ufac_ocr`).
* **Tesseract OCR**.
* Bibliotecas de suporte visual para PDF (ex: `poppler-utils`).

### 1. Configurando o Ambiente
Primeiro, isole o projeto gerando seu ambiente virtual e instalando os requisitos do backend:
```bash
cd backend
python -m venv venv
.\venv\Scripts\activate  # No Windows (use source venv/bin/activate no Mac/Linux)
pip install -r requirements.txt
```

### 2. Banco de Dados e Variáveis de Ambiente
Na raiz da pasta `/backend`, modifique o arquivo `.env` para apontar corretamente para os dados e porta do seu Postgres (o padrão do pgAdmin funciona perfeitamente).

Em seguida, popule o banco de dados inicial rodando o script:
```bash
python populate_db.py
```
Esse comando irá forçar a criação das tabelas via SQLAlchemy e alimentar as centenas de disciplinas da Grade Oficial.

### 3. Rodando o Servidor
Inicie a API via Uvicorn na porta padrão 8000:
```bash
uvicorn app.main:app --reload
```

## Testando a Rota Principal (Upload de PDF)
Com a API de pé, a forma mais rápida de processar um documento é acessar o Swagger local no navegador:
🔗 [http://localhost:8000/docs](http://localhost:8000/docs)

Ou via terminal (cURL):
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@C:\caminho\para\seu\historico_escolar.pdf"
```
A API devolverá o status do Processamento e criará o espelho no banco das matérias faltantes.
