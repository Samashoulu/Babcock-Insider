import streamlit as st
import os
from dotenv import load_dotenv

#import paths
from langchain_nvidia_ai_endpoints import ChatNVIDIA, NVIDIAEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains import create_retrieval_chain
from langchain_core.prompts import ChatPromptTemplate


load_dotenv()
st.set_page_config(
    page_title="Babcock Insider", 
    layout="centered"
)

#css part
st.markdown("""
    <style>
    /* Main Background */
    .stApp { 
        background-color: #0e1117; 
        color: #ffffff;
    }
    
    /* Clean Title visibility */
    h1, h2, h3, p, span, label {
        color: #ffffff !important;
    }
    
    /* Chat Inputs and Messages styling */
    .stChatInputContainer {
        background-color: #1a1c23 !important;
    }
    
    /* Premium Sidebar adjustment */
    [data-testid="stSidebar"] {
        background-color: #161920 !important;
        border-right: 1px solid #262730;
    }
    
    /* Sidebar Text Correction */
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] p {
        color: #ffffff !important;
    }
    </style>
    """, unsafe_allow_html=True)


MODEL_NAME = "mistralai/mistral-large-3-675b-instruct-2512"

#initialize
@st.cache_resource
def init_models():
    if not os.getenv("NVIDIA_API_KEY"):
        st.error("Critical Error: NVIDIA_API_KEY not found in your hidden .env file")
    llm = ChatNVIDIA(model=MODEL_NAME, temperature=0.1)
    embeddings = NVIDIAEmbeddings(model="nvidia/nv-embed-v1")
    return llm, embeddings

llm, embeddings = init_models()

#rag part
import os

DB_DIR = "faiss_index"

def process_handbook(file_path):
    if os.path.exists(DB_DIR):
        print("Pre-compiled database found. Loading instantly...")
        vectorstore = FAISS.load_local(DB_DIR, embeddings, allow_dangerous_deserialization=True)
        return vectorstore.as_retriever()
    
    print("First-time setup: Indexing and analyzing handbook...")
    loader = PyPDFLoader(file_path)
    docs = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=200
    )
    splits = text_splitter.split_documents(docs)
    
   
    vectorstore = FAISS.from_documents(documents=splits, embedding=embeddings)
    
    vectorstore.save_local(DB_DIR)
    
    return vectorstore.as_retriever()

#sidebar part
with st.sidebar:
    st.image("assets/babcock_logo.jpg", width=120)
    st.title("Admin Panel")
    st.info("Babcock Insider uses RAG (Retrieval-Augmented Generation) to ground AI responses directly in university policy.")
    
    if st.button("Index/Reload Handbook"):
        if os.path.exists("data/Babcock_Handbook.pdf"):
            with st.spinner("Analyzing handbook..."):
                st.session_state.retriever = process_handbook("data/Babcock_Handbook.pdf")
                st.success("Database Updated!")
        else:
            st.error("Missing 'Babcock_Handbook.pdf' in root directory.")
            
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

#chat interface part
st.title("Babcock Insider")
st.caption("Official Student Policy & Knowledge Assistant | Powered by Mistral Large 3")

if "messages" not in st.session_state:
    st.session_state.messages = []


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


if prompt := st.chat_input("Ask about registration deadlines, dressing codes, or hostels..."):
    if "retriever" not in st.session_state:
        st.warning("Please click 'Index Handbook' in the sidebar first.")
    else:
        #to save and show message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        
        with st.chat_message("assistant"):
            # The Ambassador Prompt Template (Ensures strict grounding & persona)
            prompt_style = ChatPromptTemplate.from_template("""
            You are 'The Babcock Insider', a helpful and professional Student Ambassador
            You were created by Asaolu Samuel Oluwaseyifunmi a brilliant aspiring AI security engineer
            as part of a Retrieval Augmented Generation project focused on trusted access to university policy documents.
            Use the following context to answer the student's question accurately.
            If the answer isn't in the context, politely say you don't have that specific data 
            and suggest they contact the Student Affairs Office.
            DONT HALLUCINATE AND DONT SPEAK OUT OF CONTEXT
            KINDLY REFER THEM TO STUDENT AFFAIRS
            
            Context: {context}
            Question: {input}
            
            Answer (be encouraging and concise):
            """)

            combine_docs_chain = create_stuff_documents_chain(llm, prompt_style)
            rag_chain = create_retrieval_chain(st.session_state.retriever, combine_docs_chain)

            with st.spinner("Consulting the handbook..."):
                response = rag_chain.invoke({"input": prompt})
                answer = response["answer"]
                
            
                with st.expander("Source Verification"):
                    for i, doc in enumerate(response["context"]):
                        st.write(f"Ref {i+1}: {doc.metadata.get('source', 'Handbook')} (Page {doc.metadata.get('page', 'N/A')})")
                
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})