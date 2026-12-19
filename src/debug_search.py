import sys

from store import collection, model

for question in sys.argv[1:]:
    vector = model.encode([question]).tolist()
    found = collection.query(query_embeddings=vector, n_results=3)
    print("\nQuestion:", question)
    for meta, dist in zip(found["metadatas"][0], found["distances"][0]):
        print("  ", round(dist, 3), meta["source"], "page", meta["page"])