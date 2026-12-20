from pathlib import Path

import streamlit as st

from answer import answer, summarize
from store import add_file, collection

st.set_page_config(page_title="DocSense AI", page_icon="📄", layout="wide")

st.markdown(
    """
<style>
.stApp {
    background:
        radial-gradient(circle at 85% 0%, rgba(110, 70, 220, 0.35), transparent 45%),
        radial-gradient(circle at 8% 65%, rgba(20, 130, 115, 0.18), transparent 40%),
        #0C0A2B;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0F2B2E 0%, #0B1E26 100%);
}
.hero h1 {
    font-size: 56px;
    line-height: 1.1;
    margin: 0 0 12px 0;
    color: #FFFFFF;
}
.hero h1 span { color: #34D3A2; }
.hero p { color: #C9C7E6; font-size: 18px; margin: 0; }
.brand { display: flex; align-items: center; gap: 10px; }
.brand b { font-size: 22px; color: #5EE3B5; }
.brand small { display: block; color: #9FB8B5; font-size: 12px; }
.badge {
    background: rgba(255, 255, 255, 0.12);
    border-radius: 6px;
    padding: 2px 8px;
    font-size: 13px;
}
.tip {
    background: rgba(52, 211, 162, 0.10);
    border: 1px solid rgba(52, 211, 162, 0.3);
    border-radius: 12px;
    padding: 10px 12px;
    font-size: 13px;
    color: #D5EDE6;
}
.feature {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 14px;
    padding: 14px 16px;
    color: #EDEBFA;
}
.feature small { display: block; color: #B8B6D9; margin-top: 2px; }
div[role="radiogroup"] label > div:first-child { display: none; }
div[role="radiogroup"] label {
    padding: 8px 12px;
    border-radius: 12px;
    width: 100%;
}
div[role="radiogroup"] label:has(input:checked) { background: #1F6B57; }
.stButton > button { border-radius: 999px; }
.st-key-examples, .st-key-askbox {
    background: rgba(40, 35, 110, 0.35);
    border: 1px solid rgba(130, 110, 255, 0.35);
    border-radius: 20px;
    padding: 14px 18px;
}
[data-testid="stCaptionContainer"] { color: #C9C7E6; }
</style>
""",
    unsafe_allow_html=True,
)

Path("data").mkdir(exist_ok=True)

ROBOT = Path("assets/robot.png")
LOGO = Path("assets/logo.png")

for key, value in (("history", []), ("menu", "🏠 Home")):
    if key not in st.session_state:
        st.session_state[key] = value

EXAMPLES = [
    ("What is a primary key?", ":material/search:"),
    ("What is a foreign key?", ":material/key:"),
    ("What does first normal form require?", ":material/description:"),
]


def match_label(distance):
    if distance <= 0.5:
        return "strong match"
    if distance <= 0.6:
        return "good match"
    return "fair match"


def file_counts():
    stored = collection.get(include=["metadatas"])
    counts = {}
    for m in stored["metadatas"]:
        counts[m["source"]] = counts.get(m["source"], 0) + 1
    return dict(sorted(counts.items()))


def safe_answer(question):
    try:
        return answer(question)
    except ConnectionError:
        return "Ollama is not running. Open the Ollama app, then ask again.", []


def go_home_to_summarize(name):
    st.session_state.menu = "🏠 Home"
    st.session_state.pending_summary = name


def render_sidebar(counts):
    with st.sidebar:
        if LOGO.exists():
            c1, c2 = st.columns([1, 3])
            c1.image(str(LOGO), width=48)
            c2.markdown(
                '<div class="brand"><div><b>DocSense AI</b>'
                "<small>Ask • Explore • Understand</small></div></div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="brand"><div><b>DocSense AI</b>'
                "<small>Ask • Explore • Understand</small></div></div>",
                unsafe_allow_html=True,
            )

        st.radio(
            "Menu",
            ["🏠 Home", "📁 My Documents", "🕘 History"],
            key="menu",
            label_visibility="collapsed",
        )
        st.divider()

        st.markdown("**Your Documents**")
        uploaded = st.file_uploader(
            "Upload a PDF or image",
            type=["pdf", "png", "jpg", "jpeg"],
            label_visibility="collapsed",
        )
        is_image = bool(uploaded) and uploaded.type.startswith("image")
        if uploaded and st.button("Index this file", width="stretch", type="primary"):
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

        counts = file_counts()
        st.markdown(
            f'**Indexed Files** <span class="badge">{len(counts)}</span>',
            unsafe_allow_html=True,
        )
        for name in counts:
            st.write("📄 " + name)
        if counts:
            chosen = st.selectbox(
                "File", list(counts), label_visibility="collapsed"
            )
            b1, b2 = st.columns(2)
            b1.button(
                "Summarize",
                type="primary",
                width="stretch",
                on_click=go_home_to_summarize,
                args=(chosen,),
            )
            if b2.button("Delete", width="stretch"):
                collection.delete(where={"source": chosen})
                st.rerun()
        else:
            st.caption("Nothing indexed yet.")

        st.markdown(
            '<div class="tip"><b>Tip</b><br>Be specific. Questions that use '
            "the words in your document work best.</div>",
            unsafe_allow_html=True,
        )


def render_item(item):
    with st.chat_message("user"):
        st.write(item["q"])
    with st.chat_message("assistant"):
        st.write(item["text"])
        for h in item["hits"]:
            label = (
                f"{h['source']}, page {h['page']} ({match_label(h['distance'])})"
            )
            with st.expander(label):
                st.write(h["text"])


def page_home():
    top = st.columns([6, 1])
    if top[1].button("Clear Chat", icon=":material/delete:", width="stretch"):
        st.session_state.history = []
        st.rerun()

    if "pending_summary" in st.session_state:
        name = st.session_state.pop("pending_summary")
        with st.spinner("Summarizing..."):
            try:
                text = summarize(name)
            except ConnectionError:
                text = "Ollama is not running. Open the Ollama app, then try again."
        st.session_state.history.append(
            {"q": f"Summarize {name}", "text": text, "hits": []}
        )
    if "pending" in st.session_state:
        question = st.session_state.pop("pending")
        with st.spinner("Thinking..."):
            text, hits = safe_answer(question)
        st.session_state.history.append(
            {"q": question, "text": text, "hits": hits}
        )

    if not st.session_state.history:
        left, right = st.columns([1, 2])
        if ROBOT.exists():
            left.image(str(ROBOT))
        right.markdown(
            '<div class="hero"><h1>Document <span>Q&amp;A</span></h1>'
            "<p>Ask a specific question, or summarize a file from the sidebar."
            "<br>Every answer shows the pages it came from.</p></div>",
            unsafe_allow_html=True,
        )
        with st.container(key="examples"):
            st.markdown("**Try these examples:**")
            cols = st.columns(len(EXAMPLES))
            for col, (q, icon) in zip(cols, EXAMPLES):
                if col.button(q, icon=icon, width="stretch"):
                    st.session_state.pending = q
                    st.rerun()
    else:
        for item in st.session_state.history:
            render_item(item)

    with st.container(key="askbox"):
        question = st.chat_input("Ask a question about your documents...")
    if question:
        st.session_state.pending = question
        st.rerun()

    if not st.session_state.history:
        f1, f2, f3 = st.columns(3)
        f1.markdown(
            '<div class="feature"><b>Cited answers</b>'
            "<small>Source pages shown for every answer</small></div>",
            unsafe_allow_html=True,
        )
        f2.markdown(
            '<div class="feature"><b>Private</b>'
            "<small>Runs on your computer, no upload</small></div>",
            unsafe_allow_html=True,
        )
        f3.markdown(
            '<div class="feature"><b>PDF and images</b>'
            "<small>Scanned pages are read with OCR</small></div>",
            unsafe_allow_html=True,
        )


def page_documents(counts):
    st.title("My Documents")
    c1, c2 = st.columns(2)
    c1.metric("Indexed files", len(counts))
    c2.metric("Total chunks", sum(counts.values()))
    if not counts:
        st.info("Nothing indexed yet. Upload a file in the sidebar.")
    for name, n in counts.items():
        a, b, c = st.columns([5, 2, 2])
        a.write("📄 " + name)
        b.write(f"{n} chunks")
        if c.button("Delete", key=f"del_{name}"):
            collection.delete(where={"source": name})
            st.rerun()
    st.caption("Delete removes a file from search, not from the data folder.")


def page_history():
    st.title("History")
    st.caption("Questions from this session. History clears when the app restarts.")
    if not st.session_state.history:
        st.info("No questions yet.")
    for item in reversed(st.session_state.history):
        with st.expander(item["q"]):
            st.write(item["text"])
            for h in item["hits"]:
                st.caption(f"{h['source']}, page {h['page']}")


counts = file_counts()
render_sidebar(counts)

menu = st.session_state.menu
if menu == "🏠 Home":
    page_home()
elif menu == "📁 My Documents":
    page_documents(file_counts())
else:
    page_history()