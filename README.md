For a Data Engineer and Associate Software Engineer, your README should look professional, modular, and easy to navigate. Since you are building this for your portfolio, it needs to highlight the RAG (Retrieval-Augmented Generation) architecture clearly.
Copy and paste the content below into a file named README.md in your project root.

📚 RAG Textbook AI Assistant
An intelligent PDF-based Q&A system designed to help students query government textbooks. This project utilizes a Retrieval-Augmented Generation (RAG) architecture to provide accurate, context-aware answers directly from uploaded documents.
🛠️ Tech Stack
LLM: Google Gemini 1.5 Flash / 2.0 Flash (Generative AI)
Orchestration: LangChain & LangChain-Classic
Vector Database: Pinecone (Serverless Vector Search)
Frontend: Streamlit (Interactive Web UI)
Data Processing: PyPDF & RecursiveCharacterTextSplitter

✨ Features
PDF Ingestion: Automatically chunks and embeds textbook data into a high-dimensional vector space.
Semantic Search: Uses Pinecone to retrieve the most relevant snippets based on user queries, not just keyword matching.
Contextual Accuracy: The AI is strictly grounded in the textbook context to prevent "hallucinations."
Namespace Isolation: Support for multiple books/chapters using Pinecone namespaces.

🚀 Getting Started
1. Prerequisites
Python 3.10+
Google AI Studio API Key (Gemini)
Pinecone API Key & Index
2. Installation
Clone the repository and install the dependencies:
Bash
git clone https://github.com/Savi-uop/RAG_Textbook_Reader.git
cd rag-textbook-bot
pip install -r requirements.txt

3. Environment Setup
Create a .env file in the root directory and add your credentials:
Plaintext
GOOGLE_API_KEY=your_gemini_api_key
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=your_index_name

4. Usage
Step 1: Ingest Data (Upload your textbook to the vector store)
Bash
python ingest.py

Step 2: Launch the App
Bash
streamlit run app.py


🏗️ System Architecture
Ingestion: PDF text is extracted and split into chunks of ~1000 characters with a 200-character overlap.
Embedding: Chunks are converted into vectors using Google's text-embedding-004 model.
Retrieval: When a user asks a question, the top-$k$ most similar chunks are retrieved from Pinecone.
Augmentation: The chunks are injected into a System Prompt.
Generation: Gemini generates a final answer based only on the provided context.

⚖️ Troubleshooting (Common Errors)
429 Resource Exhausted: This project implements Exponential Backoff to handle Gemini Free Tier rate limits. If you hit a hard limit, wait 60 seconds for the token bucket to refill.
404 Not Found: Ensure you are using the stable model string (e.g., gemini-1.5-flash) as beta endpoints are subject to change.

👨‍💻 Author
[Arunoda Jayasundara] Associate Software Engineer | Data Engineer [https://www.linkedin.com/in/arunoda-jayasundara-4377261a2/]

