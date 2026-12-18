import io
import sys
from pathlib import Path

import pymupdf
import pytesseract
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def split_text(text, size=150, overlap=30):
    words = text.split()
    chunks = []
    step = size - overlap
    for start in range(0, len(words), step):
        piece = " ".join(words[start:start + size])
        chunks.append(piece)
        if start + size >= len(words):
            break
    return chunks


def page_text(page):
    text = page.get_text().strip()
    if len(text) < 50:
        picture = page.get_pixmap(dpi=200)
        image = Image.open(io.BytesIO(picture.tobytes("png")))
        text = pytesseract.image_to_string(image).strip()
    return text


def chunk_pdf(path):
    result = []
    doc = pymupdf.open(path)
    for number, page in enumerate(doc, start=1):
        for piece in split_text(page_text(page)):
            result.append({"page": number, "text": piece})
    return result


def chunk_image(path):
    text = pytesseract.image_to_string(Image.open(path))
    return [{"page": 1, "text": piece} for piece in split_text(text)]


def chunk_file(path):
    if Path(path).suffix.lower() == ".pdf":
        return chunk_pdf(path)
    return chunk_image(path)


if __name__ == "__main__":
    chunks = chunk_file(sys.argv[1])
    print("Number of chunks:", len(chunks))
    for c in chunks:
        print("--- page", c["page"], "---")
        print(c["text"][:150])