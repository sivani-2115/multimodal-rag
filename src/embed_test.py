from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "I know Python and SQL.",
    "Which programming languages can she use?",
    "The weather in Chennai is hot today.",
]
vectors = model.encode(sentences)
print("Numbers per sentence:", len(vectors[0]))

print("Python vs question:", util.cos_sim(vectors[0], vectors[1]).item())
print("Python vs weather: ", util.cos_sim(vectors[0], vectors[2]).item())