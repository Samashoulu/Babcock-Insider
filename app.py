import streamlit as st
import os
import requests
from dotenv import load_dotenv

from langchain_nvidia_ai_endpoints import NVIDIAEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ==========================================
# CONFIGURATION
# ==========================================

load_dotenv()

st.set_page_config(
    page_title="Babcock Insider",
    layout="centered"
)

MODEL_NAME = "nvidia/nemotron-3-nano-30b-a3b"
EMBEDDING_MODEL = "nvidia/nemotron-3-embed-1b"

DB_DIR = "faiss_index"
HANDBOOK_PATH = "data/Babcock_Handbook.pdf"


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* Main Background */
.stApp {
    background-color: #0e1117;
    color: #ffffff;
}

/* Text visibility */
h1, h2, h3, p, span, label {
    color: #ffffff !important;
}

/* Chat Input */
.stChatInputContainer {
    background-color: #1a1c23 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #161920 !important;
    border-right: 1px solid #262730;
}

/* Sidebar Text */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] p {
    color: #ffffff !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# INITIALIZE EMBEDDINGS
# ==========================================

@st.cache_resource
def init_embeddings():

    if not os.getenv("NVIDIA_API_KEY"):
        st.error(
            "Critical Error: NVIDIA_API_KEY not found in your .env file."
        )
        st.stop()

    embeddings = NVIDIAEmbeddings(
        model=EMBEDDING_MODEL
    )

    return embeddings


embeddings = init_embeddings()


# ==========================================
# PROCESS HANDBOOK
# ==========================================

def process_handbook(file_path):

    # Load existing FAISS database
    if os.path.exists(DB_DIR):

        print(
            "Pre-compiled database found. "
            "Loading instantly..."
        )

        vectorstore = FAISS.load_local(
            DB_DIR,
            embeddings,
            allow_dangerous_deserialization=True
        )

        return vectorstore.as_retriever(
            search_kwargs={"k": 4}
        )


    # Create FAISS database
    print(
        "First-time setup: "
        "Indexing and analyzing handbook..."
    )

    loader = PyPDFLoader(file_path)

    docs = loader.load()


    # Split handbook into chunks
    text_splitter = RecursiveCharacterTextSplitter(

        chunk_size=1000,

        chunk_overlap=200

    )


    splits = text_splitter.split_documents(docs)


    # Create vector database
    vectorstore = FAISS.from_documents(

        documents=splits,

        embedding=embeddings

    )


    # Save database locally
    vectorstore.save_local(DB_DIR)


    return vectorstore.as_retriever(

        search_kwargs={"k": 4}

    )


# ==========================================
# DIRECT NVIDIA API GENERATION
# ==========================================

def generate_answer(question, documents):

    api_key = os.getenv("NVIDIA_API_KEY")


    if not api_key:

        raise ValueError(
            "NVIDIA_API_KEY is missing from your .env file."
        )


    # Combine retrieved handbook chunks
    context = "\n\n".join(

        [

            f"""
SOURCE: {doc.metadata.get('source', 'Babcock Handbook')}
PAGE: {doc.metadata.get('page', 'Unknown')}

{doc.page_content}
"""

            for doc in documents

        ]

    )


    # System instructions
    system_prompt = """
You are Babcock Insider, a helpful and professional
student policy and knowledge assistant.

Your purpose is to help students understand information
from official Babcock University handbook documents.

STRICT RULES:

1. Answer ONLY using the handbook context provided.

2. Do NOT invent information.

3. Do NOT make assumptions.

4. If the answer is not contained in the provided context,
clearly say that you do not have enough information from
the available handbook.

5. When the answer is unavailable, advise the student to
contact the appropriate university office or Student Affairs.

6. Be helpful, professional, encouraging, and concise.

7. Do not claim information that is unsupported by the
provided handbook context.

You were created as a Retrieval-Augmented Generation (RAG)
project to demonstrate trusted access to university policy
documents.
"""


    user_prompt = f"""
HANDBOOK CONTEXT:

{context}


STUDENT QUESTION:

{question}


ANSWER:
"""


    url = (
        "https://integrate.api.nvidia.com/"
        "v1/chat/completions"
    )


    headers = {

        "Authorization": f"Bearer {api_key}",

        "Content-Type": "application/json"

    }


    payload = {

        "model": MODEL_NAME,

        "messages": [

            {

                "role": "system",

                "content": system_prompt

            },

            {

                "role": "user",

                "content": user_prompt

            }

        ],

        "temperature": 0.1,

        "max_tokens": 700

    }


    # Send request directly to NVIDIA API
    response = requests.post(

        url,

        headers=headers,

        json=payload,

        timeout=120

    )


    # Raise an error if the request failed
    if response.status_code != 200:
        print("NVIDIA STATUS:", response.status_code)
        print("NVIDIA RESPONSE:", response.text)

    response.raise_for_status()
   
    data = response.json()


    # Return AI response
    return data["choices"][0]["message"]["content"]


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.image(
        "assets/babcock_logo.jpg",
        width=120
    )


    st.title("Admin Panel")


    st.info(
        "Babcock Insider uses Retrieval-Augmented "
        "Generation (RAG) to ground AI responses "
        "directly in university policy documents."
    )


    # Index handbook
    if st.button("Index/Reload Handbook"):


        if os.path.exists(HANDBOOK_PATH):


            with st.spinner(
                "Analyzing handbook..."
            ):


                st.session_state.retriever = (
                    process_handbook(
                        HANDBOOK_PATH
                    )
                )


                st.success(
                    "Handbook database is ready!"
                )


        else:

            st.error(
                "Missing Babcock_Handbook.pdf "
                "inside the data folder."
            )


    # Clear chat
    if st.button("Clear Chat"):


        st.session_state.messages = []


        st.rerun()


# ==========================================
# MAIN CHAT INTERFACE
# ==========================================

st.title("Babcock Insider")


st.caption(
    "Official Student Policy & Knowledge Assistant "
    "| Powered by NVIDIA AI"
)


# Initialize chat history
if "messages" not in st.session_state:

    st.session_state.messages = []


# Display previous messages
for message in st.session_state.messages:


    with st.chat_message(
        message["role"]
    ):


        st.markdown(
            message["content"]
        )


# ==========================================
# CHAT
# ==========================================

if prompt := st.chat_input(

    "Ask about registration deadlines, dressing codes, or hostels..."

):


    # Ensure handbook has been indexed
    if "retriever" not in st.session_state:


        st.warning(
            "Please click 'Index/Reload Handbook' "
            "in the sidebar first."
        )


    else:


        # Save user message
        st.session_state.messages.append(

            {

                "role": "user",

                "content": prompt

            }

        )


        # Display user message
        with st.chat_message("user"):


            st.markdown(prompt)


        # Assistant response
        with st.chat_message("assistant"):


            try:


                with st.spinner(
                    "Consulting the handbook..."
                ):


                    # Retrieve relevant handbook sections
                    documents = (
                        st.session_state.retriever.invoke(
                            prompt
                        )
                    )


                    # Generate answer using NVIDIA API
                    answer = generate_answer(

                        prompt,

                        documents

                    )


                # Show answer
                st.markdown(answer)


                # Show sources
                with st.expander(
                    "Source Verification"
                ):


                    for i, doc in enumerate(documents):


                        source = doc.metadata.get(

                            "source",

                            "Babcock Handbook"

                        )


                        page = doc.metadata.get(

                            "page",

                            "N/A"

                        )


                        st.write(

                            f"Ref {i + 1}: "

                            f"{source} "

                            f"(Page {page})"

                        )


                # Save assistant message
                st.session_state.messages.append(

                    {

                        "role": "assistant",

                        "content": answer

                    }

                )


            except requests.exceptions.RequestException as e:


                st.error(
                    "Unable to contact the NVIDIA AI service. "
                    "Please try again."
                )


                print(
                    f"NVIDIA API error: {e}"
                )


            except Exception as e:


                st.error(
                    "An unexpected error occurred."
                )


                print(
                    f"Application error: {e}"
                )