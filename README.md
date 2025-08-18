# RAG-application

A **Retrieval-Augmented Generation (RAG)** chatbot built with **LangChain**, **Google Generative AI (Gemini)**, and **Streamlit**.
This app allows you to upload documents (**PDF, TXT, DOCX**) and interact with them in a conversational Q\&A format.

---

## 🚀 Features

* 📂 Upload and process **PDF, TXT, and DOCX** files
* 🧠 Uses **FAISS vector store** + **Google Gemini embeddings** for retrieval
* 💬 Ask natural language questions about your document
* 🎯 Strict RAG setup – answers are **only based on the document**, not outside knowledge
* 🖥️ Streamlit interface with a chat-style UI
* ⚡ Lightweight and fast (uses `gemini-1.5-flash`)

---

## 🛠️ Tech Stack

* [LangChain](https://www.langchain.com/) – RAG framework
* [Google Generative AI](https://ai.google.dev/) – Gemini LLM + embeddings
* [FAISS](https://faiss.ai/) – Vector similarity search
* [Streamlit](https://streamlit.io/) – Web UI
* [dotenv](https://pypi.org/project/python-dotenv/) – Environment management

---

## 📦 Installation

1. **Clone the repository**

```bash
git clone https://github.com/your-username/rag-chatbot.git
cd rag-chatbot
```

2. **Create and activate a virtual environment**

```bash
python -m venv venv
source venv/bin/activate   # On macOS/Linux
venv\Scripts\activate      # On Windows
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
   Create a `.env` file in the project root and add your **Google API Key**:

```
GOOGLE_API_KEY=your_google_api_key_here
```

---

## ▶️ Usage

Run the Streamlit app:

```bash
streamlit run app.py
```

1. Upload a **PDF, TXT, or DOCX** file
2. Click **"Process File"**
3. Start asking questions in the chat interface

---

## 📷 Screenshots

### Upload & Process File

![Upload Example](https://via.placeholder.com/800x400.png?text=Upload+File+Screenshot)

### Chat Interface

![Chat Example](https://via.placeholder.com/800x400.png?text=Chat+Interface+Screenshot)

---

## ⚡ Project Structure

```
📂 rag-chatbot
 ├── app.py             # Streamlit UI
 ├── model.py           # RAG pipeline (loading, splitting, embeddings, retrieval, chatbot)
 ├── requirements.txt   # Dependencies
 ├── .env.example       # Example environment variables
 └── README.md          # Documentation
```

---

## 🔮 Future Improvements

* ✅ Add conversation memory
* ✅ Support multiple file uploads
* ✅ Summarization of entire documents
* ✅ Voice input/output
* ✅ Dark mode toggle

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you’d like to improve.

---

## 📜 License

This project is licensed under the **MIT License**.

---

Would you like me to also generate a **`requirements.txt`** file (based on your imports) so your GitHub project is complete?
