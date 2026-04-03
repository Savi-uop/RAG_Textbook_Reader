import os
from langchain_google_genai import ChatGoogleGenerativeAI
# Corrected Imports for 2026 Standards
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_core.prompts import ChatPromptTemplate

def get_rag_chain(vector_store):
    """
    Builds the RAG chain using an active Pinecone vector store object.
    """
    if vector_store is None:
        return None

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash", 
        temperature=0.3,
        convert_system_message_to_human=True,
        max_retries=10,
        timeout=120
    )

    # Define the Retrieval strategy
    retriever = vector_store.as_retriever(search_kwargs={"k": 2})

    # System Prompt Design
    system_prompt = (
        "You are an expert academic assistant helping a student with a government textbook. "
        "Use the provided context snippets to answer the question accurately.\n\n"
        "Context: {context}"
    )
    
    qa_prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])

    # Build the Final Chain
    question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)
    
    return rag_chain