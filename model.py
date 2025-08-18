from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from dotenv import load_dotenv
import os

# -------- Environment --------
load_dotenv()

# -------- Helpers --------
def format_document(retrieved_docs):
    if not retrieved_docs:
        return "No relevant context found."
    return "\n\n".join(doc.page_content for doc in retrieved_docs)

def file_to_retriever(file_path: str):
    """Convert a PDF, TXT, or DOCX file into a retriever (vector store)."""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        loader = PyPDFLoader(file_path)
    elif ext == ".txt":
        loader = TextLoader(file_path, encoding="utf-8")
    elif ext == ".docx":
        loader = Docx2txtLoader(file_path)
    else:
        raise ValueError("Unsupported file format. Please use PDF, TXT, or DOCX.")

    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=50)
    chunks = splitter.split_documents(docs)

    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    vector_store = FAISS.from_documents(chunks, embeddings)

    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4}
    )

# -------- Global LLM --------
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    temperature=0.3,
    max_tokens=500
)

system_prompt = (
    "You are an assistant for question-answering tasks.\n"
    "Use the following pieces of retrieved context to answer the question.\n"
    "If you don't know the answer, say that you don't know.\n"
    "Use three sentences maximum and keep the answer concise.\n\n"
    "{context}"
)

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}")
])

# -------- Chatbot --------
def chatbot(retriever, query: str):
    """Answer a query using context from the retriever."""
    try:
        qa_chain = create_stuff_documents_chain(llm, prompt)
        rag_chain = create_retrieval_chain(retriever, qa_chain)
        response = rag_chain.invoke({"input": query})
        return response.get("answer", "Sorry, I couldn't generate an answer.")
    except Exception as e:
        return f"Error while generating answer: {e}"
