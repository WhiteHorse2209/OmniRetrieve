# OmniRetrieve 🔍

OmniRetrieve is a **Secure Lexical RAG (Retrieval-Augmented Generation) Dashboard** designed for efficient document analysis and intelligent querying. It combines robust user authentication, high-performance lexical search (BM25), and OpenAI's GPT models to provide a professional-grade document intelligence tool.

## 🚀 Features

-   **Secure Authentication:** User registration and login system powered by MongoDB and `bcrypt` hashing.
-   **Lexical RAG Engine:** Utilizes the BM25 algorithm for precise, keyword-based context retrieval.
-   **PDF Support:** Seamlessly upload and index PDF documents for instant analysis.
-   **Intelligent Chat:** Interactive chat interface leveraging OpenAI's LLMs with retrieved context.
-   **Golden Ratio UI:** A sleek, dark-mode dashboard built with Streamlit, optimized using mathematical design principles.
-   **Scalable Storage:** Integrated with MongoDB for user management and persistence.

## 🛠️ Tech Stack

-   **Frontend:** [Streamlit](https://streamlit.io/)
-   **Search Engine:** [Rank-BM25](https://github.com/dorianbrown/rank_bm25)
-   **LLM Integration:** [OpenAI API](https://openai.com/)
-   **Database:** [MongoDB](https://www.mongodb.com/)
-   **Security:** [Bcrypt](https://pypi.org/project/bcrypt/)
-   **PDF Processing:** [PyPDF](https://pypi.org/project/pypdf/)

## 📋 Prerequisites

Before you begin, ensure you have the following installed:
-   Python 3.9+
-   MongoDB (Running locally or via Atlas)
-   OpenAI API Key

## ⚙️ Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/WhiteHorse2209/OmniRetrieve.git
    cd OmniRetrieve
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Set up environment variables:**
    Create a `.env` file in the root directory and add your credentials:
    ```env
    OPENAI_API_KEY=your_openai_api_key_here
    ```

## 🚀 Usage

1.  **Start MongoDB** (if running locally).
2.  **Run the application:**
    ```bash
    streamlit run app.py
    ```
3.  **Register/Login:** Create an account to access the dashboard.
4.  **Upload PDFs:** Use the sidebar to upload your documents.
5.  **Query:** Ask questions about your documents in the chat interface.

## 📁 Project Structure

```text
OmniRetrieve/
├── app.py              # Main Streamlit application and UI
├── database.py         # MongoDB connection and user auth logic
├── rag_engine.py       # Lexical search (BM25) and text chunking
├── requirements.txt    # Python dependencies
└── .gitignore          # Git exclusion rules
```

## 🛡️ Security Note

This project uses `bcrypt` for secure password storage. Ensure your MongoDB instance is properly secured and your OpenAI API key is never committed to version control.

## 📄 License

[MIT License](LICENSE) (Change this if you prefer a different license)
