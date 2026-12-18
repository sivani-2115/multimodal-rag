import pymupdf

doc = pymupdf.open("data/sample.pdf")
print("Number of pages:", len(doc))

for number, page in enumerate(doc, start=1):
    text = page.get_text()
    print("--- Page", number, "---")
    print(text[:300])