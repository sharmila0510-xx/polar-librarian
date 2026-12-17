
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
DISTANCE_THRESHOLD = 0.50


def search_chunks(question, top_k=3):
    """
    Find relevant document passages using semantic search.
    Return only passages within the distance threshold.
    """

    if not question.strip():
        return []

    if collection.count() == 0:
        print("No documents available in the database!")
        return []

    # Convert question into an embedding
    question_embedding = model.encode(
        [question],
        normalize_embeddings=True
    )

    # Search ChromaDB
    results = collection.query(
        query_embeddings=question_embedding.tolist(),
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    matches = []

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    for i in range(len(documents)):

        distance = distances[i]

        # Reject unrelated passages
        if distance > DISTANCE_THRESHOLD:
            continue

        matches.append({
            "source": metadatas[i]["source"],
            "page": metadatas[i]["page"],
            "chunk_id": metadatas[i]["chunk_id"],
            "text": documents[i],
            "distance": round(distance, 4)
        })

    return matches


# Test semantic search
if __name__ == "__main__":

    print("\n================================")
    print("       POLAR LIBRARIAN")
    print("       SEMANTIC SEARCH")
    print("================================")

    while True:

        question = input("\nAsk a question (type exit to stop): ")

        if question.lower().strip() == "exit":
            print("Thank you for using Polar Librarian!")
            break

        results = search_chunks(question)

        if not results:
            print("\nNot in the library.")
            continue

        print("\n========== SEARCH RESULTS ==========")

        for i, result in enumerate(results, start=1):

            print(f"\nResult {i}")
            print("Source:", result["source"])
            print("Page:", result["page"])
            print("Chunk ID:", result["chunk_id"])
            print("Distance:", result["distance"])
            print("\nContent:")
            print(result["text"])
            print("-" * 50)
