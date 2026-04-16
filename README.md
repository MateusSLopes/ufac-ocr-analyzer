# Analisador Inteligente de Histórico Escolar (UFAC)

Este projeto é uma aplicação *Full-Stack* (React + FastAPI) construída para automatizar a leitura, extração e análise de históricos escolares em formato PDF. Este repositório foca agilizar o processo acadêmico cruzando as informações extraídas via OCR com a grade curricular base para diagnosticar pendências, horas e créditos exigidos.

## Funcionalidades

* **Interface Amigável:** Frontend em React (Vite) para submissão fácil de arquivos PDF.
* **OCR Inteligente e Tolerante a Falhas:** Extração dos dados do PDF mapeando e normalizando falhas comuns de leitura do Tesseract (ex: trocar 0 por letras).
* **Parser de Histórico:** Reconhece Nome, Matrícula, Curso Atual e lista de disciplinas Aprovadas com cruzamento via código UFAC.
* **Sistema de Dependências:** Avalia os créditos vencidos, horas cumpridas e disciplinas trancadas ou não cursadas, e retorna de forma visual o que falta cursar.
* **Background Tasks:** O OCR é disparado assincronamente assim que o documento é submetido, sem prender a thread da API principal (o cliente verifica via Polling).
* **Banco de Dados Local:** Persistência no PostgreSQL das análises e disciplinas da Grade Oficial.

## Tecnologias e Stack

* **Frontend:** React, Vite, CSS
* **Backend:** Python 3, FastAPI, Uvicorn (ASGI)
* **Banco de Dados:** PostgreSQL e SQLAlchemy (ORM)
* **Extração PDF/OCR:** PyTesseract e pdf2image

---

## Como Rodar o Projeto

### Pré-requisitos
* **Node.js** (v18+) e NPM.
* **Python 3.9+** e Pip instalados.
* Servidor **PostgreSQL** local rodando (`ufac_ocr`).
* **Tesseract OCR** e bibliotecas de suporte visual para PDF (ex: `poppler-utils`).

### 1. Configurando o Backend e Banco de Dados
Na pasta `/backend`, crie um arquivo `.env` para apontar corretamente para os dados do seu Postgres.

Isole o ambiente virtual e instale as dependências:
```bash
# Se o .venv estiver na raiz do projeto:
.\.venv\Scripts\activate  # No Windows
cd backend

# Instale as dependências
pip install -r requirements.txt
```

Em seguida, popule o banco de dados inicial (isso criará as tabelas e adicionará a Grade Oficial de Sistemas de Informação):
```bash
python populate_db.py
```

Por fim, inicie a API do backend:
```bash
uvicorn app.main:app --reload
```
A API rodará em `http://localhost:8000`.

### 2. Configurando o Frontend
Agora, abra um *segundo terminal* na pasta raiz, navegue para o frontend, baixe os pacotes Node e execute a interface:
```bash
cd frontend
npm install
npm run dev
```
O Vite iniciará o frontend na porta padrão. Ao abrir a URL indicada no terminal (ex: `http://localhost:5173`), você verá a interface do Analisador pronta para uso. Basta fazer o upload do PDF e aguardar o processamento!

---

## Testando via Terminal (Opcional)
Se preferir não usar o frontend, pode subir o PDF via cURL:
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@C:\caminho\para\seu\historico_escolar.pdf"
```
A API vai rodar o OCR em Background. Você pode checar o status e o resultado com um GET nas rotas estipuladas no Swagger: [http://localhost:8000/docs](http://localhost:8000/docs).
