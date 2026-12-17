
import requests
import re
from pydantic import BaseModel
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os

from search import search_chunks
from chunks import extract_pages_from_pdf, split_into_chunks
from embedding_store import model, collection


class QuestionRequest(BaseModel):
    question: str


app = FastAPI(
    title="Polar Librarian API",
    description="Offline AI Research Assistant",
    version="1.0.0"
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

SAFETY_KEYWORDS = [
    "emergency", "fire", "injury", "injured", "accident",
    "evacuation", "evacuate", "rescue", "first aid",
    "medical emergency", "power failure", "power outage",
    "hypothermia", "frostbite", "storm", "blizzard",
    "gas leak", "chemical spill", "equipment failure",
    "distress", "survival", "danger", "trapped"
]

SAFETY_NOTICE = (
    "SAFETY ALERT: Follow your station's approved emergency "
    "procedures. Do not rely on this assistant as a substitute "
    "for emergency response."
)


def detect_safety_question(question):
    question = question.lower()
    return any(
        keyword in question
        for keyword in SAFETY_KEYWORDS
    )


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

        pages = extract_pages_from_pdf(file_path)

        if not pages:
            raise HTTPException(
                status_code=400,
                detail="No extractable text found in this PDF. Scanned PDFs need OCR."
            )

        documents = []
        metadatas = []
        ids = []

        chunk_id = 1

        for page_data in pages:

            page_chunks = split_into_chunks(page_data["text"])

            for chunk in page_chunks:

                if not chunk.strip():
                    continue

                documents.append(chunk)

                metadatas.append({
                    "source": filename,
                    "page": int(page_data["page"]),
                    "chunk_id": str(chunk_id)
                })

                ids.append(f"{filename}_{chunk_id}")
                chunk_id += 1

        if not documents:
            raise HTTPException(
                status_code=400,
                detail="No readable text chunks found in this PDF."
            )

        embeddings = model.encode(
            documents,
            normalize_embeddings=True
        )

        collection.delete(
            where={"source": filename}
        )

        collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )

        extracted_text = "\n".join(
            page["text"] for page in pages
        )

        return {
            "message": "PDF uploaded and indexed successfully",
            "filename": filename,
            "total_pages": len(pages),
            "indexed_chunks": len(documents),
            "pages": pages,
            "text_preview": extracted_text[:500]
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"PDF processing failed: {str(error)}"
        )


@app.delete("/documents/{filename}")
def delete_document(filename: str):

    filename = os.path.basename(filename)
    file_path = os.path.join(UPLOAD_DIR, filename)

    if not os.path.isfile(file_path):
        raise HTTPException(
            status_code=404,
            detail="Uploaded document not found"
        )

    try:
        collection.delete(
            where={"source": filename}
        )

        os.remove(file_path)

        return {
            "message": "Document deleted successfully",
            "filename": filename
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document deletion failed: {str(error)}"
        )


@app.post("/ask")
def ask_question(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        return {
            "status": "error",
            "message": "Please enter a question."
        }

    # Detect emergency-related questions
    safety_mode = detect_safety_question(question)

    safety_response = {
        "safety_mode": safety_mode,
        "safety_notice": SAFETY_NOTICE if safety_mode else None
    }

    # Retrieve relevant passages
    results = search_chunks(question, top_k=1)

    if not results:
        return {
            "status": "not_found",
            "answer": "Not in the library.",
            "sources": [],
            **safety_response
        }

    # Prepare document context
    context_parts = []
    source_map = {}

    for index, result in enumerate(results, start=1):

        source_id = f"SOURCE {index}"

        source_map[source_id] = {
            "source": result["source"],
            "page": result["page"]
        }

        context_parts.append(
            f"""
[{source_id}]
Filename: {result['source']}
Page: {result['page']}
Passage: {result['text']}
"""
        )

   
    context = "\n".join(context_parts)

    safety_instructions = ""

    if safety_mode:
        safety_instructions = """
SAFETY-FIRST MODE:
- Treat the question as a potentially serious safety issue.
- Use only safety instructions explicitly stated in the document context.
- Never add, assume, or modify emergency or medical procedures.
- Do not combine instructions from unrelated situations.
- Do not recommend physical actions unless the retrieved text clearly supports them.
- If the context does not provide enough information, reply exactly:
  Not in the library.
"""

    prompt = f"""
You are Polar Librarian, an offline document-based assistant.

Answer the question using ONLY the DOCUMENT CONTEXT.

STRICT RULES:
- Answer in English.
- Write one short paragraph of 2 to 4 sentences.
- Answer only what the user asked.
- Include only information directly supported by the retrieved passages.
- Never use outside knowledge or personal assumptions.
- Never add extra steps, warnings, treatments, or recommendations.
- Do not combine unrelated source passages.
- Do not repeat information.
- Every factual statement must have an appropriate citation.
- Put citations immediately after the supported statement.
- Use only [SOURCE 1], [SOURCE 2], or [SOURCE 3].
- Never invent filenames, page numbers, or source details.
- If the documents do not contain enough relevant information, reply exactly:
  Not in the library.

{safety_instructions}

DOCUMENT CONTEXT:
{context}

QUESTION:
{question}

Write only the final answer:
"""



    # Generate answer using local Ollama
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2:1b",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0,
                    "num_predict": 180
                }
            },
            timeout=120
        )

        response.raise_for_status()
        answer = response.json()["response"].strip()

    except requests.RequestException as error:
        return {
            "status": "error",
            "message": f"Local AI error: {str(error)}",
            **safety_response
        }

    # Handle unsupported answers
    if "not in the library" in answer.lower():
        return {
            "status": "not_found",
            "answer": "Not in the library.",
            "sources": [],
            **safety_response
        }

    # Replace source labels with actual PDF details
    def replace_citation(match):

        source_id = match.group(1).upper()

        if source_id not in source_map:
            return ""

        source = source_map[source_id]

        return (
            f"({source['source']}, Page {source['page']})"
        )

    answer = re.sub(
        r"\[SOURCE\s+(\d+)\]",
        replace_citation,
        answer,
        flags=re.IGNORECASE
    )

    answer = re.sub(
        r"\[SOURCE[^\]]*\]",
        "",
        answer,
        flags=re.IGNORECASE
    )

    answer = re.sub(r"\s+", " ", answer).strip()

    sources = [
        {
            "source": result["source"],
            "page": result["page"],
            "passage": result["text"][:300]
        }
        for result in results
    ]

    return {
        "status": "success",
        "question": question,
        "answer": answer,
        "sources": sources,
        **safety_response
    }
