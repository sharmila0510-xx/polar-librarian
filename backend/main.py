
import requests
from pydantic import BaseModel
from search import search_chunks
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from extract import extract_pdf_text
import os

class QuestionRequest(BaseModel):
    question: str


app = FastAPI(
    title="Polar Librarian API",
    description="Offline AI Research Assistant",
    version="1.0.0"
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Polar Librarian Backend is Running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Polar Librarian",
        "offline_ready": True
    }


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    filename = os.path.basename(file.filename)
    file_path = os.path.join(UPLOAD_DIR, filename)

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded PDF is empty"
        )

    try:
        with open(file_path, "wb") as f:
            f.write(content)

        pages = extract_pdf_text(file_path)
        total_pages = len(pages)

        extracted_text = "\n".join(
            page["text"] for page in pages
        )

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"PDF processing failed: {str(error)}"
        )

    return {
        "message": "PDF uploaded and processed successfully",
        "filename": filename,
        "total_pages": total_pages,
        "pages": pages,
        "text_preview": extracted_text[:500]
    }


@app.post("/ask")
def ask_question(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        return {
            "status": "error",
            "message": "Please enter a question."
        }

    # Step 1: Retrieve relevant passages
    results = search_chunks(question, top_k=3)

    if not results:
        return {
            "status": "not_found",
            "answer": "Not in the library.",
            "sources": []
        }

    # Step 2: Prepare document context
    context = ""

    for result in results:
        context += (
            f"\nSource: {result['source']}\n"
            f"Page: {result['page']}\n"
            f"Content: {result['text']}\n"
        )

    # Step 3: Prepare strict AI prompt
    prompt = f"""
You are Polar Librarian, an offline research assistant.

Answer using ONLY the information in DOCUMENT CONTEXT.

STRICT RULES:
- Never use your general knowledge.
- Never invent facts.
- If the answer is unavailable in the context,
  respond exactly: Not in the library.
- Explain in simple English.
- Give a complete answer in 2 to 4 sentences
  when enough information is available.
- Do not repeat the question as the answer.
- Do not provide unrelated information.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

Write the actual answer now:
"""

    # Step 4: Generate answer using local Ollama
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2:1b",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0,
                    "num_predict": 200
                }
            },
            timeout=120
        )

        response.raise_for_status()
        answer = response.json()["response"].strip()

    except requests.RequestException as error:
        return {
            "status": "error",
            "message": f"Local AI error: {str(error)}"
        }

    # Step 5: Handle unsupported answers
    if "not in the library" in answer.lower():
        return {
            "status": "not_found",
            "answer": "Not in the library.",
            "sources": []
        }

    # Step 6: Return answer and source citations
    sources = [
        {
            "source": result["source"],
            "page": result["page"]
        }
        for result in results
    ]

    return {
        "status": "success",
        "question": question,
        "answer": answer,
        "sources": sources
    }
