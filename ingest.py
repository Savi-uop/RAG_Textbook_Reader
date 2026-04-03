import os
import time
import streamlit as st
from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv


load_dotenv() 

# Now this will correctly find the key from your .env file
PINECONE_KEY = os.getenv("PINECONE_API_KEY")
# Initialize Pinecone Client
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
INDEX_NAME = "textbook-bot"

# Global Check: Create index if it doesn't exist (Runs once in the app lifecycle)
if INDEX_NAME not in [idx.name for idx in pc.list_indexes()]:
    pc.create_index(
        name=INDEX_NAME,
        dimension=3072, 
        metric='cosine',
        spec=ServerlessSpec(cloud='aws', region='us-east-1')
    )

def process_pdf_to_pinecone(pdf_path, textbook_id):
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        task_type="retrieval_document",
        output_dimensionality=768
    )
    index = pc.Index(INDEX_NAME)
    
    # --- PRODUCTION LOGIC: CHECK IF EXISTS ---
    stats = index.describe_index_stats()
    if textbook_id in stats.get('namespaces', {}):
        st.success(f"⚡ Cloud Match Found! Loading '{textbook_id}' instantly...")
        return PineconeVectorStore(index=index, embedding=embeddings, namespace=textbook_id)

    # --- IF NOT EXISTS: PROCESS & UPLOAD ---
    st.info("🆕 New Textbook detected. Starting Cloud Indexing...")
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()
    
    # Optimized chunking for high-density textbooks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=300)
    splits = text_splitter.split_documents(docs)

    # Use smaller batches to stay under Gemini's Free Tier TPM (Tokens Per Minute)
    batch_size = 5 
    
    # Initialize the store with the first chunk
    vector_store = PineconeVectorStore.from_documents(
        [splits[0]], embeddings, index_name=INDEX_NAME, namespace=textbook_id
    )

    progress_bar = st.progress(0)
    for i in range(1, len(splits), batch_size):
        batch = splits[i : i + batch_size]
        try:
            vector_store.add_documents(batch)
            time.sleep(3) # Respect Gemini rate limits
        except Exception as e:
            if "429" in str(e):
                st.warning("Rate limit hit. Cooling down 20s...")
                time.sleep(20)
                vector_store.add_documents(batch) # Retry
            else: raise e
        
        progress_bar.progress(min((i + batch_size) / len(splits), 1.0))

    return vector_store