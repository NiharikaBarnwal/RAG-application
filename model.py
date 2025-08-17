from langchain_huggingface import HuggingFaceEmbeddings, HuggingFacePipeline
from transformers import pipeline
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.prompts import PromptTemplate
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from langchain.chains.summarize import load_summarize_chain
from langchain.memory import CombinedMemory, ConversationBufferWindowMemory, ConversationSummaryMemory, ConversationSummaryBufferMemory
from dotenv import load_dotenv

load_dotenv()

# -------- Helpers --------
def format_document(retrieved_docs):
    if not retrieved_docs:
        return "No relevant context found."
    return "\n\n".join(doc.page_content for doc in retrieved_docs)

def pdf_to_retriever(pdf_path: str):
    """Convert a PDF into a retriever (vector store)."""
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    chunks = splitter.split_documents(docs)

    embedding = HuggingFaceEmbeddings()
    vector_store = FAISS.from_documents(chunks, embedding)

    return vector_store.as_retriever(search_type="similarity_score_threshold", search_kwargs={"score_threshold": 0.3, "k": 3}
)

# -------- Global LLM --------
pipe = pipeline("text2text-generation", model="google/flan-t5-base", device=-1)
llm = HuggingFacePipeline(pipeline=pipe)
parser = StrOutputParser()

memory = ConversationSummaryBufferMemory(
    llm=llm,
    max_token_limit=200,   # limit history length
    return_messages=False, # we just want text
    memory_key="history"
)

def chatbot(retriever, query: str):
    """Answer a query using context from the retriever."""
    docs = retriever.invoke(query)
    if not docs:
        return "I don’t know. That’s not in the document."

    prompt = PromptTemplate(
        template=(
            "Answer the question using only the following context and chat history:\n\n"
            "{context}\n\n"
            "Chat History:\n{history}\n\n"
            "Question: {question}\n"
            "Answer:"
        ),
        input_variables=["context", "question"],
    )

    chain = (
        RunnableParallel({
            "context": retriever | RunnableLambda(lambda docs: format_document(docs or [])),
            "history": RunnableLambda(lambda _: memory.load_memory_variables({})["history"]),
            "question": RunnablePassthrough(),
        })
        | prompt
        | llm
        | parser
    )

    result = chain.invoke(query)
    memory.save_context({"question": query}, {"answer": result})
    return result

def evaluate_retriever(retriever, eval_set):
    correct = 0
    for q, expected in eval_set:
        docs = retriever.get_relevant_documents(q)
        if any(expected.lower() in d.page_content.lower() for d in docs):
            correct += 1
    return correct / len(eval_set)
