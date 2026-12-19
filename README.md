# Multi-Modal Document Q&A (RAG)

Ask questions about your PDFs and images and get answers with file and page sources. Everything runs locally: no API keys, and documents never leave the computer.

## How it works

File (PDF or image) > text extraction, or OCR for scanned pages > chunks > embeddings > ChromaDB > retrieval > local LLM > answer with sources

- **Reading:** PyMuPDF reads typed PDF text. Pages with almost no text, and image files, go through Tesseract OCR.
- **Chunking:** 150-word chunks with 30 words of overlap, each tagged with its page number.
- **Search:** sentence-transformers (all-MiniLM-L6-v2) creates embeddings, and ChromaDB finds the closest chunks by cosine distance.
- **"Not found" handling:** chunks farther than a distance cut-off (0.70) are dropped. If nothing is left, or the model says the context does not contain the answer, the app says "Not found" and shows no sources.
- **Answering:** Llama 3.2 (3B) via Ollama answers using only the retrieved text.
- **Sources:** the pages shown come from the search results, not from the model, because the model invented page numbers when asked to cite. Each source shows a match label (strong, good or fair) based on its distance.
- **Interface:** Streamlit chat page with a sidebar to upload, summarize and delete files, example questions, OCR preview for images and expandable source text.

## Tech stack

Python 3.12, PyMuPDF, Tesseract OCR, pytesseract, Pillow, sentence-transformers, ChromaDB, Ollama (llama3.2:3b), Streamlit

## Results

Tested on 21 questions: 15 answerable from the indexed documents (a DBMS notes PDF and a PNG screenshot) and 6 that no document answers.

| Measure | Score |
|---|---|
| Out-of-scope questions answered "Not found" | 6/6 |
| Right page retrieved (answerable questions) | 12/15 |
| Correct answers overall | 18/21 |

Answers are checked by a keyword that a correct answer must contain, which is a rough test, so each failure was also read by hand. The questions are few, they cover one set of notes, and the distance cut-off was tuned on the same questions, so treat the scores as indicative.

### Known failures

- **Candidate key:** search found the right page, but the model kept only a bracketed label and gave an incomplete answer.
- **Tool names in a table (Pillow):** the correct chunks scored farther away than an unrelated question, so no cut-off can fix it.
- **Paraphrased wording ("final write condition"):** search missed the right chunk. The short form "What is Final Write?" works, so matching depends on how closely the wording follows the notes.

## Limitations

- Search is sensitive to wording, and exact names inside tables are matched poorly. Adding keyword search next to the embeddings would likely help.
- Summaries use up to 10 evenly spaced chunks, so long documents may be only partly covered.
- OCR makes occasional character errors, and a page with some typed text plus a picture of text only has its typed text read.
- Images are read as text only, not interpreted.
- Runs on CPU: about 3 seconds per answer once the model is loaded, and about 25 seconds for the first answer after a long idle period.
- Small local models can make mistakes, so check the shown sources.

## Run it

1. Install Python 3.12, [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) (default folder) and [Ollama](https://ollama.com).
2. In Command Prompt:

```
py -3.12 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
ollama pull llama3.2:3b
streamlit run src\app.py
```

3. Upload a PDF or image, click **Index this file**, then ask a question.

To score the system, add questions to `tests/questions.csv` and run `python src\evaluate.py`. To see raw distances without the cut-off, run `python src\debug_search.py "your question"`.