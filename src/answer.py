import sys

import ollama

from retrieve import search
from store import collection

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
        keep_alive="30m",
    )
    content = reply["message"]["content"]
    if NOT_FOUND.lower() in content.lower():
        return NOT_FOUND, []
    return content, hits


def summarize(source, max_chunks=10):
    got = collection.get(where={"source": source})
    pairs = sorted(
        zip(got["ids"], got["documents"]),
        key=lambda p: int(p[0].rsplit("-", 1)[1]),
    )
    texts = [doc for _, doc in pairs]
    if not texts:
        return "No text found for this file."
    step = max(1, len(texts) // max_chunks)
    picked = texts[::step][:max_chunks]
    prompt = (
        "Summarize the text below in 5 short bullet points. "
        "Use only the text. Do not add outside knowledge.\n\n"
        + "\n\n".join(picked)
    )
    reply = ollama.chat(
        model="llama3.2:3b",
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0},
        keep_alive="30m",
    )
    return reply["message"]["content"]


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