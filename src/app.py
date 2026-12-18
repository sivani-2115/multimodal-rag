from pathlib import Path

import streamlit as st

from answer import answer, summarize
from store import add_file, collection

st.set_page_config(page_title="Document Q&A", layout="centered")

st.markdown(
    """
<style>
.stApp {
    background: linear-gradient(135deg, #0B1B4D 0%, #2A1458 55%, #5B1647 100%);
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1E40AF 0%, #9D174D 100%);
}
h1 {
    display: inline-block;
    background: linear-gradient(90deg, #F9A8D4, #93C5FD);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
[data-testid="stCaptionContainer"] {
    color: #E5E7EB;
}
</style>
""",
    unsafe_allow_html=True,
)

Path("data").mkdir(exist_ok=True)

if "history" not in st.session_state:
    st.session_state.history = []

EXAMPLES = [
    "What is a primary key?",
    "What is a foreign key?",
    "What does first normal form require?",
]


def match_label(distance):
    if distance <= 0.5:
        return "strong match"
    if distance <= 0.6:
        return "good match"
    return "fair match"


def indexed_files():
    stored = collection.get(include=["metadatas"])
    return sorted({m["source"] for m in stored["metadatas"]})


with st.sidebar:
    st.header("Your documents")
    uploaded = st.file_uploader(
        "Upload a PDF or image", type=["pdf", "png", "jpg", "jpeg"]
    )
    is_image = bool(uploaded) and uploaded.type.startswith("image")
    if is_image:
        st.image(uploaded, caption="Preview")
    if uploaded and st.button("Index this file", use_container_width=True):
        target = Path("data") / uploaded.name
        target.write_bytes(uploaded.getbuffer())
        with st.spinner("Reading and indexing..."):
            count = add_file(str(target))
        if count:
            st.success(f"Stored {count} chunks")
            if is_image:
                got = collection.get(where={"source": uploaded.name})
                pairs = sorted(
                    zip(got["ids"], got["documents"]),
                    key=lambda p: int(p[0].rsplit("-", 1)[1]),
                )
                with st.expander("Text read by OCR"):
                    st.write(" ".join(doc for _, doc in pairs))
        else:
            st.warning("No readable text was found in this file.")

    st.subheader("Indexed files")
    names = indexed_files()
    if names:
        for n in names:
            st.write(n)
        st.caption(f"{len(names)} files, {collection.count()} chunks")
        chosen = st.selectbox("Choose a file", names)
        col1, col2 = st.columns(2)
        if col1.button("Summarize", use_container_width=True):
            with st.spinner("Summarizing..."):
                summary = summarize(chosen)
            st.session_state.history.append(
                {"q": f"Summarize {chosen}", "text": summary, "hits": []}
            )
        if col2.button("Delete", use_container_width=True):
            collection.delete(where={"source": chosen})
            st.rerun()
        st.caption("Delete removes the file from search, not from the data folder.")
    else:
        st.caption("Nothing indexed yet.")

    if st.button("Clear chat", use_container_width=True):
        st.session_state.history = []
        st.rerun()

st.title("Document Q&A")
st.caption(
    "Ask a specific question, or summarize a file from the sidebar. "
    "Answers come only from your documents."
)

question = st.chat_input("Ask a question about your documents")
if not question:
    question = st.session_state.pop("pending", None)
if question:
    with st.spinner("Thinking..."):
        text, hits = answer(question)
    st.session_state.history.append({"q": question, "text": text, "hits": hits})

if not st.session_state.history:
    st.write("Try an example:")
    cols = st.columns(len(EXAMPLES))
    for col, q in zip(cols, EXAMPLES):
        if col.button(q, use_container_width=True):
            st.session_state.pending = q
            st.rerun()

for item in st.session_state.history:
    with st.chat_message("user"):
        st.write(item["q"])
    with st.chat_message("assistant"):
        st.write(item["text"])
        for h in item["hits"]:
            label = f"{h['source']}, page {h['page']} ({match_label(h['distance'])})"
            with st.expander(label):
                st.write(h["text"])