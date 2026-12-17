# Polar Librarian

**An Offline-First AI Assistant for Polar Research Stations**

Polar Librarian is an AI-powered question-answering assistant designed for researchers working in remote polar environments where internet connectivity may be limited or unavailable.

It uses Retrieval-Augmented Generation (RAG) to answer questions from uploaded PDF documents and provides source references so users can verify the information.

## Features

- **Offline-first Q&A:** Ask questions using locally stored documents.
- **PDF Upload:** Upload and index PDF reference documents.
- **RAG-based Search:** Retrieve relevant information using semantic search.
- **Source Citations:** Display document names, page numbers, and relevant passages.
- **Safety-First Mode:** Display safety alerts for potentially dangerous situations.
- **Document Management:** Upload and delete reference documents.
- **Local AI:** Generate answers using Ollama without relying on cloud AI APIs.

## Tech Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI |
| LLM | Ollama – Llama 3.2 (1B) |
| Embeddings | Sentence Transformers – all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| PDF Processing | Python PDF extraction |

## Project Structure

```text
polar-librarian/
│
├── backend/
│   ├── main.py
│   ├── search.py
│   ├── chunks.py
│   ├── embedding_store.py
│   ├── extract.py
│   ├── documents/
│   └── chunks/
│
├── frontend/
│   ├── src/
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

## Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- Ollama

### 1. Clone the Repository

```bash
git clone https://github.com/sharmila0510-xx/polar-librarian.git
cd polar-librarian
```

### 2. Set Up Ollama

Install Ollama and download the model:

```bash
ollama pull llama3.2:1b
```

### 3. Start the Backend

```bash
cd backend
pip install fastapi uvicorn python-multipart pypdf sentence-transformers chromadb requests
uvicorn main:app --reload
```

Backend runs at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 4. Start the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the frontend at:

`http://localhost:5173`

## How It Works

1. Upload a PDF reference document.
2. The backend extracts text and splits it into smaller chunks.
3. The embedding model converts the chunks into vector representations.
4. ChromaDB stores the vectors for semantic retrieval.
5. When a user asks a question, relevant document chunks are retrieved.
6. Ollama generates an answer using the retrieved context.
7. The assistant displays the answer with document and page citations.

## Safety Notice

Polar Librarian is intended as a general reference assistant. Its answers must not replace approved station emergency procedures, trained personnel, or official medical and safety guidance.

Always follow your station's established emergency protocols.

## Project Goal

To make important reference information accessible to polar researchers even when internet connectivity is unavailable, while providing traceable answers from local documents.

---

**Developed for HackNorth – Polar Librarian Project**