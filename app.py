import json
import os
import re

import requests
import streamlit as st
from dotenv import load_dotenv

from langchain_nvidia_ai_endpoints import NVIDIAEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter



load_dotenv()

st.set_page_config(
    page_title="Babcock Insider",
    layout="centered"
)

MODEL_NAME = "nvidia/nemotron-3.5-lightning-30b-a3b"
EMBEDDING_MODEL = "nvidia/nemotron-3-embed-1b"

DB_DIR = "faiss_index"
HANDBOOK_PATH = "data/Babcock_Handbook.pdf"

# Nemotron reasoning models leak a full chain-of-thought into the
# response unless this literal control string is passed. Plain
# instructions like "don't explain your reasoning" do NOT disable it.
THINKING_TAG_RE = re.compile(r"<think>.*?</think>", re.DOTALL)

#css part

st.markdown(
    """
    <style>

    .stApp {
        background-color: #0e1117;
        color: #ffffff;
    }

    h1, h2, h3, p, span, label {
        color: #ffffff !important;
    }

    .stChatInputContainer {
        background-color: #1a1c23 !important;
    }

    [data-testid="stSidebar"] {
        background-color: #161920 !important;
        border-right: 1px solid #262730;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] p {
        color: #ffffff !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# EMBEDDINGS
# ==========================================

@st.cache_resource
def init_embeddings():

    api_key = os.getenv("NVIDIA_API_KEY")

    if not api_key:
        raise ValueError(
            "NVIDIA_API_KEY not found in environment variables."
        )

    return NVIDIAEmbeddings(
        model=EMBEDDING_MODEL
    )


try:
    embeddings = init_embeddings()

except Exception as e:
    st.error("Unable to initialize NVIDIA embeddings.")
    st.caption(f"Error: {e}")
    st.stop()


# ==========================================
# HANDBOOK PROCESSING
# ==========================================

def process_handbook(file_path):

    if not os.path.exists(file_path):
        raise FileNotFoundError(
            f"Handbook not found: {file_path}"
        )

    if os.path.exists(DB_DIR):

        vectorstore = FAISS.load_local(
            DB_DIR,
            embeddings,
            allow_dangerous_deserialization=True
        )

        return vectorstore.as_retriever(
            search_kwargs={"k": 4}
        )

    loader = PyPDFLoader(file_path)

    docs = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    splits = text_splitter.split_documents(docs)

    vectorstore = FAISS.from_documents(
        documents=splits,
        embedding=embeddings
    )

    vectorstore.save_local(DB_DIR)

    return vectorstore.as_retriever(
        search_kwargs={"k": 4}
    )


# ==========================================
# NVIDIA AI RESPONSE
# ==========================================

def generate_answer(question, documents):

    api_key = os.getenv("NVIDIA_API_KEY")

    if not api_key:
        raise ValueError(
            "NVIDIA_API_KEY is missing."
        )

    context = "\n\n".join(
        [
            f"""
SOURCE: Babcock University Student Handbook
PAGE: {doc.metadata.get("page", "Unknown")}

{doc.page_content}
"""
            for doc in documents
        ]
    )

    system_prompt = """You are Babcock Insider, a helpful and professional
student policy and knowledge assistant.

Your purpose is to help students understand information
from official Babcock University handbook documents.

STRICT RULES:

1. Answer ONLY using the handbook context provided.

2. Do NOT invent information or make assumptions.

3. If the answer is not contained in the provided context,
clearly say that you do not have enough information from
the available handbook.

4. When appropriate, advise the student to contact the
relevant university office or Student Affairs.

5. Be concise, direct, helpful, and professional.

6. Do NOT explain your reasoning process.

7. Do NOT describe how you searched, analyzed, checked,
or interpreted the handbook.

8. Never say things such as:
"I need to check..."
"Let me look..."
"I need to find..."
"I need to search..."
or similar reasoning statements.

9. Never reveal internal reasoning, planning,
or chain-of-thought. Never output <think> tags.

10. Give ONLY the final answer.

11. Do not repeat information unnecessarily.

12. FORMAT: answer in short, separate lines — one point per
line (a brief lead-in line if needed, then each distinct fact,
condition, or step on its own line). Avoid long paragraphs.
"""

    user_prompt = f"""
HANDBOOK CONTEXT:

{context}


STUDENT QUESTION:

{question}


Give a direct final answer to the student, formatted as short,
separate lines.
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
        "max_tokens": 500,
        "stream": True,
        # This is the actual switch: Nemotron 3 / 3.5's chat template
        # (inherited from the Qwen3 lineage) only reads this field to
        # decide whether to emit a reasoning pass. Plain-text
        # instructions in the system/user prompt (e.g. "/no_think",
        # "detailed thinking off") are silently ignored by this model
        # family — that's why the previous fix didn't work.
        "chat_template_kwargs": {
            "enable_thinking": False
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        stream=True,
        timeout=120
    )

    if response.status_code != 200:

        error_message = response.text

        print(
            f"NVIDIA API Error "
            f"{response.status_code}: "
            f"{error_message}"
        )

        raise requests.exceptions.RequestException(
            f"NVIDIA API returned status "
            f"{response.status_code}"
        )

    raw_answer = ""

    for line in response.iter_lines():

        if not line:
            continue

        decoded_line = line.decode("utf-8")

        if not decoded_line.startswith("data: "):
            continue

        data_string = decoded_line[6:]

        if data_string == "[DONE]":
            break

        try:

            data = json.loads(data_string)

            choices = data.get("choices", [])

            if not choices:
                continue

            delta_obj = choices[0].get("delta", {})

            # Some NIM deployments stream reasoning separately under
            # "reasoning_content" instead of inside "content" — skip
            # it explicitly so it can never end up on screen even if
            # the model ignores /no_think.
            delta = delta_obj.get("content", "")

            if delta:

                raw_answer += delta

                # Strip any <think>...</think> block that has fully
                # closed so it's never shown, even as a fallback.
                visible_answer = THINKING_TAG_RE.sub(
                    "", raw_answer
                ).strip()

                yield visible_answer

        except json.JSONDecodeError:
            continue

        except (KeyError, IndexError):
            continue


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
        "in official university policy documents."
    )

    if st.button("Index / Reload Handbook"):

        try:

            with st.spinner(
                "Preparing handbook database..."
            ):

                st.session_state.retriever = (
                    process_handbook(
                        HANDBOOK_PATH
                    )
                )

            st.success(
                "Handbook database is ready!"
            )

        except Exception as e:

            st.error(
                "Unable to process the handbook."
            )

            print(
                f"Handbook processing error: {e}"
            )


    if st.button("Clear Chat"):

        st.session_state.messages = []

        st.rerun()


# ==========================================
# MAIN INTERFACE
# ==========================================

st.title("Babcock Insider")

st.caption(
    "Official Student Policy & Knowledge Assistant "
    "| Powered by NVIDIA AI"
)


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []


if "retriever" not in st.session_state:

    try:

        st.session_state.retriever = (
            process_handbook(
                HANDBOOK_PATH
            )
        )

    except Exception as e:

        st.error(
            "Unable to load the handbook database."
        )

        print(
            f"Retriever initialization error: {e}"
        )


# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================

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

    if "retriever" not in st.session_state:

        st.warning(
            "The handbook database is not available."
        )

    else:

        st.session_state.messages.append(
            {
                "role": "user",
                "content": prompt
            }
        )


        with st.chat_message("user"):

            st.markdown(prompt)


        with st.chat_message("assistant"):

            try:

                with st.spinner(
                    "Consulting the handbook..."
                ):

                    documents = (
                        st.session_state.retriever.invoke(
                            prompt
                        )
                    )


                response_placeholder = st.empty()

                full_answer = ""


                for answer_chunk in generate_answer(
                    prompt,
                    documents
                ):

                    full_answer = answer_chunk

                    response_placeholder.markdown(
                        full_answer + "▌"
                    )


                if full_answer:

                    response_placeholder.markdown(
                        full_answer
                    )

                else:

                    full_answer = (
                        "I could not generate an answer "
                        "from the available handbook context."
                    )

                    response_placeholder.markdown(
                        full_answer
                    )


                with st.expander(
                    "Source Verification"
                ):

                    for i, doc in enumerate(documents):

                        page = doc.metadata.get(
                            "page",
                            "N/A"
                        )


                        if isinstance(page, int):

                            page = page + 1


                        st.write(
                            f"**Ref {i + 1}:** "
                            f"Babcock University "
                            f"Student Handbook "
                            f"(PDF Page {page})"
                        )


                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": full_answer
                    }
                )


            except requests.exceptions.RequestException as e:

                st.error(
                    "Unable to contact the NVIDIA AI service."
                )

                st.caption(
                    "Please try again in a moment."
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