import streamlit as st
import tempfile
import os
from model import file_to_retriever, chatbot
import asyncio
import nest_asyncio

# Patch event loop for Streamlit
try:
    asyncio.get_running_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

nest_asyncio.apply()

# ---------- Constants ----------
MAX_FILE_SIZE_MB = 20  # Maximum file size allowed

# ---------- Page config ----------
st.set_page_config(page_title="📚 RAG Chatbot", layout="wide")
st.title("📚 RAG Application (PDF, TXT & DOCX)")

# ---------- CSS for chat ----------
st.markdown("""
<style>
.chat-container {
    max-height: 400px;
    overflow-y: auto;
    padding: 10px;
    background-color: #0e1117;
    color: #ffffff;
}
.msg-user { 
    background: #986988;
    float:right;
    text-align:right; 
    border-radius: 12px;
    padding: 8px 12px; 
    margin-bottom: 8px;
}
.msg-bot { 
    background: #181d27; 
    float:left;
    text-align:left;
    padding: 8px 12px; 
    border-radius: 12px; 
    margin-bottom: 16px; /* extra space after bot message */
}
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
def handle_process_file(uploaded_file):
    if uploaded_file is None:
        st.warning("Please upload a file first.")
        return

    if uploaded_file.size > MAX_FILE_SIZE_MB * 1024 * 1024:
        st.error(f"File is too large. Max size is {MAX_FILE_SIZE_MB} MB.")
        return

    try:
        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp:
            tmp.write(uploaded_file.getbuffer())
            tmp_path = tmp.name

        # Create retriever
        st.session_state.retriever = file_to_retriever(tmp_path)
        st.session_state.chat_history.clear()
        st.session_state.query = ""
        st.success(f"{uploaded_file.name} processed successfully! You can now chat.")

        # Remove temp file after processing
        os.remove(tmp_path)

    except ValueError as ve:
        st.error(str(ve))
    except Exception as e:
        st.error(f"Error processing file: {e}")

def handle_send():
    query = st.session_state.query.strip()
    if not query:
        st.warning("Please enter a question.")
        return
    if not st.session_state.retriever:
        st.warning("Please upload and process a file first.")
        return
    try:
        with st.spinner("Thinking..."):
            answer = chatbot(st.session_state.retriever, query)
        st.session_state.chat_history.append((query, answer))
        st.session_state.query = ""
    except Exception as e:
        st.error(f"Error generating answer: {e}")

# ---------- UI ----------
uploaded_file = st.file_uploader("Upload File", type=["pdf", "txt", "docx"])

if st.button("Process File"):
    handle_process_file(uploaded_file)

if st.session_state.retriever:
    st.subheader("💬 Chat with your File")
    
    # Chat history container (scrollable)
    chat_container = st.container()
    with chat_container:
        st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
        if not st.session_state.chat_history:
            st.info("No messages yet — ask a question below.")
        else:
            for q, a in st.session_state.chat_history:
                st.markdown(f"<div class='msg-user'>{q}</div>", unsafe_allow_html=True)
                st.markdown(f"<div class='msg-bot'>{a}</div>", unsafe_allow_html=True)
                st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)  # extra space

        st.markdown("</div>", unsafe_allow_html=True)

    st.text_input("Ask something about the file:", key="query")
    st.button("Send", key="send", on_click=handle_send)
else:
    st.info("ℹ️ Upload a PDF, TXT, or DOCX file above to start chatting.")
