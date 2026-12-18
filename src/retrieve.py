import sys

from store import collection, model

MAX_DISTANCE = 0.65


def search(question, k=3):
    query_vector = model.encode([question]).tolist()
    found = collection.query(query_embeddings=query_vector, n_results=k)

    results = []
    for text, meta, dist in zip(
        found["documents"][0], found["metadatas"][0], found["distances"][0]
    ):
        if dist <= MAX_DISTANCE:
            results.append(
                {
                    "text": text,
                    "source": meta["source"],
                    "page": meta["page"],
                    "distance": dist,
                }
            )
    return results


if __name__ == "__main__":
    question = sys.argv[1]
    hits = search(question)
    if not hits:
        print("Nothing relevant found.")
    for r in hits:
        print(round(r["distance"], 3), r["source"], "page", r["page"])
        print(r["text"][:200])
        print()