import streamlit as st
import os
from database import DatabaseManager
from rag_engine import LexicalEngine
from openai import OpenAI
from dotenv import load_dotenv
from pypdf import PdfReader
import io

# Initialize session state
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "username" not in st.session_state:
    st.session_state.username = None
if "engine" not in st.session_state:
    st.session_state.engine = LexicalEngine()
if "messages" not in st.session_state:
    st.session_state.messages = []

load_dotenv()
db = DatabaseManager()

# Custom CSS with Golden Ratio and Dark Mode Pro aesthetic
GOLDEN_RATIO = 1.618
st.markdown(f"""
    <style>
    /* Main Dark Theme */
    .stApp {{
        background-color: #0E1117;
        color: #E0E0E0;
    }}
    
    /* Golden Ratio Spacing */
    .main .block-container {{
        padding-top: {2 * GOLDEN_RATIO}rem;
        padding-bottom: {2 * GOLDEN_RATIO}rem;
        max-width: 1000px;
    }}

    /* UI Elements */
    .stButton>button {{
        width: 100%;
        border-radius: 5px;
        background-color: #262730;
        color: white;
        border: 1px solid #4B4B4B;
        transition: all 0.3s ease;
    }}
    
    .stButton>button:hover {{
        border-color: #FF4B4B;
        color: #FF4B4B;
        background-color: #1E1E1E;
    }}

    /* Console Style */
    .console-box {{
        background-color: #000000;
        border: 1px solid #333;
        border-radius: 4px;
        padding: 10px;
        font-family: 'Courier New', Courier, monospace;
        color: #00FF00;
        margin-top: 10px;
        font-size: 0.9rem;
    }}

    /* Login/Sign-up Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 20px;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
    }}

    .stTabs [aria-selected="true"] {{
        background-color: #262730;
        border-bottom: 2px solid #FF4B4B;
    }}
    </style>
""", unsafe_allow_html=True)

def login_page():
    st.title("OmniRetrieve")
    st.subheader("Secure Lexical RAG Dashboard")
    
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Log In")
            
            if submit:
                success, message = db.authenticate_user(username, password)
                if success:
                    st.session_state.authenticated = True
                    st.session_state.username = username
                    st.rerun()
                else:
                    st.error(message)
    
    with tab2:
        with st.form("signup_form"):
            new_user = st.text_input("New Username")
            new_pass = st.text_input("New Password", type="password")
            confirm_pass = st.text_input("Confirm Password", type="password")
            submit = st.form_submit_button("Create Account")
            
            if submit:
                if new_pass != confirm_pass:
                    st.error("Passwords do not match.")
                elif len(new_pass) < 6:
                    st.error("Password must be at least 6 characters.")
                else:
                    success, message = db.register_user(new_user, new_pass)
                    if success:
                        st.success(message)
                    else:
                        st.error(message)

def dashboard():
    # Sidebar
    with st.sidebar:
        st.title(f"Welcome, {st.session_state.username}")
        if st.button("Logout"):
            st.session_state.authenticated = False
            st.session_state.username = None
            st.rerun()
        
        st.divider()
        
        # API Configuration
        api_key = st.text_input("Groq API Key", type="password", value=os.environ.get("GROQ_API_KEY", ""))
        if not api_key:
            st.warning("Please provide a Groq API Key.")
        
        st.divider()
        
        # File Uploader
        uploaded_files = st.file_uploader("Upload Documents (.txt, .md, .pdf)", type=["txt", "md", "pdf"], accept_multiple_files=True)
        if uploaded_files:
            docs = []
            for uploaded_file in uploaded_files:
                if uploaded_file.name.endswith(".pdf"):
                    # PDF Extraction
                    pdf_reader = PdfReader(io.BytesIO(uploaded_file.read()))
                    content = ""
                    for page in pdf_reader.pages:
                        content += page.extract_text() + "\n"
                else:
                    # Text/Markdown Extraction
                    content = uploaded_file.read().decode("utf-8")
                
                docs.append({"id": uploaded_file.name, "text": content})
            
            if st.button("Index Documents"):
                with st.spinner("Indexing..."):
                    st.session_state.engine.index_documents(docs)
                st.success(f"Indexed {len(docs)} documents.")

    # Main Chat Interface
    st.title("OmniRetrieve Chat")
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat Input
    if prompt := st.chat_input("Ask a question about your documents..."):
        if not api_key:
            st.error("Groq API Key missing. Check sidebar.")
            return

        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # RAG Step: Retrieve
        context_chunks, metadata = st.session_state.engine.retrieve_context(prompt, top_k=5)
        
        # Show Console Metadata
        with st.expander("🛠️ Retrieval Console", expanded=True):
            if metadata:
                st.markdown("<div class='console-box'>", unsafe_allow_html=True)
                for i, meta in enumerate(metadata):
                    st.text(f"CHUNK_ID: {meta['id']} | SCORE: {meta['score']}")
                    with st.expander(f"📄 View Chunk Content ({meta['id']})"):
                        st.info(context_chunks[i])
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.info("No relevant chunks found in index.")

        # Synthesis Step: Groq LLM
        with st.chat_message("assistant"):
            if not context_chunks:
                response = "OmniRetrieve Keyword Indexing could not find relevant context for this prompt."
                st.markdown(response)
            else:
                client = OpenAI(base_url="https://api.groq.com/openai/v1", api_key=api_key)
                
                context_text = "\n\n".join([f"--- Context Chunk ---\n{c}" for c in context_chunks])
                
                system_prompt = f"""You are OmniRetrieve, an AI expert that answers questions strictly based on provided context.
                RULES:
                1. Only use the context provided below.
                2. If the answer is not in the context, say: "OmniRetrieve Keyword Indexing could not find relevant context for this prompt."
                3. Do not use outside knowledge.
                
                CONTEXT:
                {context_text}
                """
                
                try:
                    chat_completion = client.chat.completions.create(
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": prompt}
                        ],
                        model="llama-3.3-70b-versatile",
                    )
                    response = chat_completion.choices[0].message.content
                    st.markdown(response)
                except Exception as e:
                    response = f"Error communicating with Groq: {str(e)}"
                    st.error(response)
            
            st.session_state.messages.append({"role": "assistant", "content": response})

def main():
    if not st.session_state.authenticated:
        login_page()
    else:
        dashboard()

if __name__ == "__main__":
    main()
