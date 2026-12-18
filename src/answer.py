import sys

import ollama

from retrieve import search

NOT_FOUND = "Not found in the documents."


def answer(question):
    hits = search(question)
    if not hits:
        return NOT_FOUND, []

    context = ""
    for h in hits:
        context += h["text"] + "\n\n"

    prompt = (
        "Answer the question using only the context below. "
        "Do not add outside knowledge and do not mention page numbers. "
        f"If the answer is not in the context, reply exactly: {NOT_FOUND}\n\n"
        f"Context:\n{context}\n"
        f"Question: {question}"
    )

    reply = ollama.chat(
        model="llama3.2:3b",
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0},
    )
    return reply["message"]["content"], hits


if __name__ == "__main__":
    text, hits = answer(sys.argv[1])
    print(text)
    print()
    seen = []
    for h in hits:
        label = f"{h['source']}, page {h['page']}"
        if label not in seen:
            seen.append(label)
    if seen:
        print("Sources:", "; ".join(seen))