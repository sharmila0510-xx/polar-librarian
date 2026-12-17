
import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).parent
CHUNK_FOLDER = BASE_DIR / "chunks"
DB_PATH = BASE_DIR / "vector_db"

print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")
print("Model loaded successfully!")

client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_or_create_collection(
    name="documents",
    metadata={"hnsw:space": "cosine"}
)


def create_embeddings():
    documents = []
    metadatas = []
    ids = []

    for file_path in CHUNK_FOLDER.glob("*.json"):
        with open(file_path, "r", encoding="utf-8") as file:
            chunks = json.load(file)

        for chunk in chunks:
            text = chunk.get("text", "").strip()

            if not text:
                continue

            source = chunk.get("source", file_path.name)
            page = int(chunk.get("page", 0))
            chunk_id = str(chunk.get("chunk_id", len(ids) + 1))

            documents.append(text)
            metadatas.append({
                "source": source,
                "page": page,
                "chunk_id": chunk_id
            })
            ids.append(f"{source}_{chunk_id}")

    if not documents:
        print("No chunks found!")
        return

    print("Total chunks:", len(documents))
    print("Generating embeddings...")

    embeddings = model.encode(
        documents,
        normalize_embeddings=True
    )

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings.tolist(),
        metadatas=metadatas
    )

    print("Embeddings stored successfully!")
    print("Total records:", collection.count())


if __name__ == "__main__":
    create_embeddings()
