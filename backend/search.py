
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

# Folder paths
BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "vector_db"

# Load embedding model
print("Loading semantic search model...")
model = SentenceTransformer("all-MiniLM-L6-v2")
print("Model loaded successfully!")

# Connect to ChromaDB
client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_or_create_collection(
    name="documents",
    metadata={"hnsw:space": "cosine"}
)

# Search settings
DISTANCE_THRESHOLD = 0.65


def search_chunks(question, top_k=3):

    if not question.strip():
        return []

    if collection.count() == 0:
        print("No documents available in the database!")
        return []

    question_embedding = model.encode(
        [question],
        normalize_embeddings=True
    )

    results = collection.query(
        query_embeddings=question_embedding.tolist(),
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    matches = []

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    print("\n========== SEARCH DEBUG ==========")

    for i in range(len(documents)):

        distance = distances[i]

        print(
            f"Result {i + 1}: "
            f"Source={metadatas[i]['source']} | "
            f"Page={metadatas[i]['page']} | "
            f"Distance={distance:.4f}"
        )

        if distance > DISTANCE_THRESHOLD:
            continue

        matches.append({
            "source": metadatas[i]["source"],
            "page": metadatas[i]["page"],
            "chunk_id": metadatas[i]["chunk_id"],
            "text": documents[i],
            "distance": round(distance, 4)
        })

    print("Accepted passages:", len(matches))
    print("==================================\n")

    return matches


if __name__ == "__main__":

    print("\nPOLAR LIBRARIAN - SEMANTIC SEARCH")

    while True:

        question = input("\nAsk a question (type exit to stop): ")

        if question.lower().strip() == "exit":
            break

        results = search_chunks(question)

        if not results:
            print("\nNot in the library.")
            continue

        for i, result in enumerate(results, start=1):

            print(f"\nResult {i}")
            print("Source:", result["source"])
            print("Page:", result["page"])
            print("Distance:", result["distance"])
            print("Content:", result["text"])
            print("-" * 50)
