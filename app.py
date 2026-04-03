import streamlit as st
import os
import tempfile
from dotenv import load_dotenv

# Import updated custom modules
from auth import auth_ui  
from ingest import pc, INDEX_NAME, process_pdf_to_pinecone 
from rag_engine import get_rag_chain

# Load environment variables
load_dotenv()

# Force layout to wide for better chat visibility
st.set_page_config(page_title="Textbook RAG Bot", page_icon="📚", layout="wide")

# --- 1. Authentication Check ---
if not auth_ui():
    st.stop()

# --- 2. Sidebar: Cloud Library & User Controls ---
st.sidebar.title("Settings")
st.sidebar.write(f"👤 Logged in as: **{st.session_state.get('username', 'User')}**")

if st.sidebar.button("Logout"):
    st.session_state["logged_in"] = False
    st.session_state.messages = [] 
    st.rerun()

st.sidebar.markdown("---")

# --- CLOUD LIBRARY LOGIC ---
st.sidebar.header("📚 Cloud Library")

# Fetch available books from Pinecone
try:
    index = pc.Index(INDEX_NAME)
    stats = index.describe_index_stats()
    # Namespaces allow us to store multiple textbooks in one index
    existing_books = list(stats.get('namespaces', {}).keys())
except Exception:
    st.sidebar.error("Cloud Connection Error. Check API Keys.")
    existing_books = []

selected_book = st.sidebar.selectbox("Choose a Textbook", ["Upload New"] + existing_books)

if selected_book == "Upload New":
    uploaded_file = st.sidebar.file_uploader("Upload PDF", type=["pdf"])
    if st.sidebar.button("Process & Index to Cloud"):
        if uploaded_file:
            # We use a temp file to give PyPDFLoader a physical path to read
            with st.spinner("Uploading to Cloud... This saves it permanently."):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    tmp_file_path = tmp_file.name
                
                # process_pdf_to_pinecone handles chunking, embedding, and cloud upload
                st.session_state.v_store = process_pdf_to_pinecone(tmp_file_path, uploaded_file.name)
                
                # Cleanup disk after cloud upload is successful
                if os.path.exists(tmp_file_path):
                    os.remove(tmp_file_path)
                
                st.sidebar.success(f"✅ {uploaded_file.name} indexed!")
                st.rerun()
        else:
            st.sidebar.error("Please upload a PDF first.")
else:
    # Instant load: Connects to the existing Cloud Namespace
    if st.sidebar.button(f"Connect to {selected_book}"):
        with st.spinner(f"Syncing {selected_book}..."):
            st.session_state.v_store = process_pdf_to_pinecone(None, selected_book)
            st.sidebar.success(f"Connected to {selected_book}")

if st.sidebar.button("Clear Chat History"):
    st.session_state.messages = []
    st.rerun()

# --- 3. Main Chat Interface ---
st.title("📖 Textbook Smart-Reader")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display persistent chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input logic
if prompt := st.chat_input("Ask a question about the textbook..."):
    # Store User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        # Check if we have an active cloud connection
        if "v_store" not in st.session_state:
            st.warning("⚠️ No textbook connected. Please select or upload a book in the sidebar.")
        else:
            with st.spinner("Searching cloud library..."):
                try:
                    # Pass the PineconeVectorStore object to the engine
                    rag_chain = get_rag_chain(st.session_state.v_store)
                    
                    # Using 'input' key to match the ChatPromptTemplate in rag_engine.py
                    response = rag_chain.invoke({"input": prompt})
                    
                    # Extract answer and context (LangChain 2026 standard)
                    answer = response.get("answer", "I couldn't find a specific answer.")
                    sources = response.get("context", [])
                    
                    st.markdown(answer)
                    
                    # Display Citations - Critical for academic textbooks
                    if sources:
                        with st.expander("View Source Context"):
                            for doc in sources:
                                # PyPDFLoader automatically extracts page numbers into metadata
                                page = doc.metadata.get('page', 'N/A')
                                st.write(f"**Page {page}:** {doc.page_content[:250]}...")

                    # Store Assistant Message
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                except Exception as e:
                    st.error(f"Engine Error: {e}")