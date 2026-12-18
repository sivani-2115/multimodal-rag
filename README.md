\# Multi-Modal Document Q\&A (RAG)



Ask questions about your PDFs and images and get answers with file and page sources. Everything runs locally: no API keys, and documents never leave the computer.



\## How it works



File (PDF or image) > text extraction, or OCR for scanned pages > chunks > embeddings > ChromaDB > retrieval > local LLM > answer with sources



\- \*\*Reading:\*\* PyMuPDF reads typed PDF text. Pages with almost no text, and image files, go through Tesseract OCR.

\- \*\*Chunking:\*\* 150-word chunks with 30 words of overlap, each tagged with its page number.

\- \*\*Search:\*\* sentence-transformers (all-MiniLM-L6-v2) creates embeddings, and ChromaDB finds the closest chunks by cosine distance.

\- \*\*"Not found" handling:\*\* chunks beyond a distance cut-off (0.65) are dropped. If nothing is left, the app says so instead of guessing.

\- \*\*Answering:\*\* Llama 3.2 (3B) via Ollama answers using only the retrieved text.

\- \*\*Sources:\*\* pages shown under each answer come from the search results, not from the model, because the model invented page numbers when asked to cite.

\- \*\*Interface:\*\* Streamlit, with upload, answer and expandable source text.



\## Tech stack



Python 3.12, PyMuPDF, Tesseract OCR, pytesseract, Pillow, sentence-transformers, ChromaDB, Ollama (llama3.2:3b), Streamlit



\## Results (small test, 5 questions)



| Measure | Score |

|---|---|

| Right page retrieved | 4/4 |

| Correct answers | 4/5 |



The failure was a table in an image: the 3B model mixed up two neighbouring rows. This is a very small test and the numbers are only indicative. The 0.65 distance cut-off was chosen from a handful of questions.



\## Limitations



\- OCR makes occasional character errors.

\- A page with some typed text plus a picture of text only has its typed text read.

\- Images are read as text only, not interpreted.

\- Small local models can make mistakes, so check the shown sources.



\## Run it



1\. Install Python 3.12, \[Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) (default folder) and \[Ollama](https://ollama.com).

2\. In Command Prompt:



```

py -3.12 -m venv venv

venv\\Scripts\\activate

pip install -r requirements.txt

ollama pull llama3.2:3b

streamlit run src\\app.py

```



3\. Upload a PDF or image, click \*\*Index this file\*\*, then ask a question.



To score the system, add questions to `tests/questions.csv` and run `python src\\evaluate.py`.

