import csv

from answer import NOT_FOUND, answer
from retrieve import search

with open("tests/questions.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

answerable = 0
page_found = 0
correct = 0

for row in rows:
    question = row["question"]
    page = int(row["page"])
    reply, _ = answer(question)

    if page == 0:
        ok = NOT_FOUND.lower() in reply.lower()
    else:
        answerable += 1
        hits = search(question)
        found = any(
            h["source"] == row["source"] and h["page"] == page for h in hits
        )
        page_found += found
        ok = row["keyword"].lower() in reply.lower()

    correct += ok
    print("PASS" if ok else "FAIL", "-", question)

print()
print(f"Right page retrieved: {page_found}/{answerable}")
print(f"Correct answers: {correct}/{len(rows)}")