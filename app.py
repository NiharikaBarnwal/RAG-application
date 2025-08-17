import streamlit as st
from model import pdf_to_retriever, chatbot
import os

# ---------- Page config ----------
st.set_page_config(page_title="📄 PDF Chatbot", layout="wide")
st.title("📄 PDF Chatbot")

# ---------- CSS ----------
st.markdown("""
<style>
.app-container { max-width: 900px; margin: 0 auto; }
.controls { background: #0e1117; padding: 12px; border-radius: 10px; box-shadow: 0 2px 6px rgba(0,0,0,0.04); }
.chat-box { background: #0e1117; padding: 14px; border-radius: 12px; }
.msg { padding:10px 14px; border-radius:12px; margin:8px 0; display:inline-block; max-width:85%; }
.user { background: #986988; float:right; text-align:right; }
.bot  { background: #181d27; float:left; text-align:left; }
.clearfix::after { content: ""; display: table; clear: both; }
.hint { color:#5c6b73; font-size:0.95rem; margin-bottom:8px; }
</style>
""", unsafe_allow_html=True)

# ---------- Session state ----------
if "retriever" not in st.session_state:
    st.session_state.retriever = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "query" not in st.session_state:
    st.session_state.query = ""

# ---------- Handlers ----------
def handle_send():
    query = st.session_state.query
    if query.strip() and st.session_state.retriever:
        with st.spinner("Thinking..."):
            answer = chatbot(st.session_state.retriever, query)
        st.session_state.chat_history.append((query, answer))
        st.session_state.query = ""

def handle_process_pdf():
    uploaded_file = st.session_state.pdf_file
    if uploaded_file is not None:
        pdf_path = os.path.join("doc", uploaded_file.name)
        with open(pdf_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        with st.spinner("Processing PDF..."):
            try:
                st.session_state.retriever = pdf_to_retriever(pdf_path)
                st.session_state.chat_history.clear()
                st.session_state.query = ""
                st.success("PDF processed successfully! You can now chat.")
            except Exception as e:
                st.error(f"Error: {e}")

# ---------- UI ----------
st.markdown("<div class='app-container'>", unsafe_allow_html=True)

with st.container():
    st.markdown("<div class='controls'>", unsafe_allow_html=True)
    st.markdown("<div class='hint'>Upload a PDF to start chatting with it.</div>", unsafe_allow_html=True)
    st.file_uploader("Upload PDF", type=["pdf"], key="pdf_file")
    st.button("Process PDF", key="process_pdf", on_click=handle_process_pdf)
    st.markdown("</div>", unsafe_allow_html=True)

    st.write("")

    # Chat area
    if st.session_state.retriever:
        st.subheader("💬 Chat with the PDF")
        st.markdown("<div class='chat-box'>", unsafe_allow_html=True)

        if not st.session_state.chat_history:
            st.info("No messages yet — ask a question below.")
        else:
            for q, a in st.session_state.chat_history:
                st.markdown(f"<div class='clearfix'><div class='msg user'>{q}</div></div>", unsafe_allow_html=True)
                st.markdown(f"<div class='clearfix'><div class='msg bot'>{a}</div></div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)
    
        st.text_input("Ask something about the PDF:", key="query")
        st.button("Send", key="send", on_click=handle_send)
    else:
        st.info("ℹ️ Upload a PDF above to start chatting.")

st.markdown("</div>", unsafe_allow_html=True)
