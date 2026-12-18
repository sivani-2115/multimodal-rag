import sys
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

from chunking import chunk_file

model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(
    "docs", metadata={"hnsw:space": "cosine"}
)


def add_file(path):
    name = Path(path).name
    chunks = chunk_file(path)
    if not chunks:
        return 0
    texts = [c["text"] for c in chunks]
    collection.delete(where={"source": name})
    collection.add(
        ids=[f"{name}-{i}" for i in range(len(chunks))],
        documents=texts,
        embeddings=model.encode(texts).tolist(),
        metadatas=[{"source": name, "page": c["page"]} for c in chunks],
    )
    return len(chunks)


if __name__ == "__main__":
    path = sys.argv[1]
    print("Stored chunks:", add_file(path))
    print("Total in database:", collection.count())