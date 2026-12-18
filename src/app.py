from pathlib import Path

import streamlit as st

from answer import answer
from store import add_file

st.title("Document Q&A")

Path("data").mkdir(exist_ok=True)

uploaded = st.file_uploader("Upload a PDF or image", type=["pdf", "png", "jpg", "jpeg"])
if uploaded and st.button("Index this file"):
    target = Path("data") / uploaded.name
    target.write_bytes(uploaded.getbuffer())
    with st.spinner("Reading and indexing..."):
        count = add_file(str(target))
    if count:
        st.success(f"{uploaded.name}: stored {count} chunks")
    else:
        st.warning("No readable text was found in this file.")

question = st.text_input("Ask a question about your documents")
if question:
    with st.spinner("Thinking..."):
        text, hits = answer(question)
    st.write(text)
    for h in hits:
        with st.expander(f"{h['source']}, page {h['page']}"):
            st.write(h["text"])