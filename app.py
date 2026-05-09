import streamlit as st
import tempfile

from utils.loader import load_pdf
from utils.splitter import split_documents
from utils.embeddings import get_embeddings
from utils.vectordb import (
    create_vectorstore,
    load_vectorstore
)
from utils.retriever import get_retriever
from utils.llm import get_llm

from utils.cache_manager import (
    get_cached_response,
    save_to_cache
)

from utils.prompts import SYSTEM_PROMPT


# ================= PAGE CONFIG ================= #

st.set_page_config(
    page_title="SentinelAI",
    page_icon="🛡️",
    layout="wide"
)


# ================= SESSION STATE ================= #

if "retriever" not in st.session_state:
    st.session_state.retriever = None

if "vectorstore" not in st.session_state:
    st.session_state.vectorstore = None


# ================= CLEAN CSS ================= #

st.markdown("""
<style>

.stApp {
    background-color: #1E293B;
    color: white;
}
            .stMarkdown,
.stChatMessage,
p,
span,
label,
div {
    color: white !important;
}

[data-testid="stChatMessageContent"] {
    color: white !important;
    font-size: 16px;
    line-height: 1.6;
}

[data-testid="stExpander"] {
    background-color: #161B22;
    border-radius: 10px;
    padding: 10px;
}

.stAlert {
    color: white !important;
}

.block-container {
    padding-top: 2rem;
}

.main-title {
    text-align: center;
    font-size: 54px;
    font-weight: bold;
    color: #00B4FF;
    margin-bottom: 5px;
}

.subtitle {
    text-align: center;
    color: #B0B0B0;
    font-size: 20px;
    margin-bottom: 35px;
}

div[data-testid="stChatMessage"] {
    background-color: #161B22;
    border-radius: 14px;
    padding: 12px;
    margin-bottom: 10px;
}

.stTextInput input {
    border-radius: 10px;
}

* SIDEBAR */
[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #0f172a 0%,
        #111827 100%
    );
    border-right: 1px solid #1e293b;
}

/* Sidebar Text */
[data-testid="stSidebar"] * {
    color: #f8fafc;
}

/* Upload Box */
[data-testid="stFileUploader"] {
    background-color: #1e293b;
    padding: 6px;
    border-radius: 10px;
    border: none;
}

/* Select Box */
.stSelectbox > div > div {
    background-color: #1e293b;
    color: white;
    border-radius: 10px;
}

/* Success Box */
.stAlert {
    border-radius: 10px;
}

/* Main Background */
.stApp {
    background: linear-gradient(
        135deg,
        #0b1120,
        #111827
    );
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ================= HEADER ================= #

st.markdown("""
<h1 class="main-title">🛡️ SentinelAI</h1>

<p class="subtitle">
AI-Powered Cybersecurity Intelligence Platform
</p>
""", unsafe_allow_html=True)

st.divider()


# ================= SIDEBAR ================= #

st.sidebar.markdown("""
<h2 style='color:white;'>
🛡️ SentinelAI
</h2>
""", unsafe_allow_html=True)


st.sidebar.markdown("### 📂 Upload PDFs")
uploaded_files = st.sidebar.file_uploader(
    "",
    type=["pdf"],
    accept_multiple_files=True,
    label_visibility="collapsed"
)


st.sidebar.markdown("---")
response_mode = st.sidebar.selectbox(
    "Response Mode",
    [
        "Detailed",
        "Concise",
        "Bullet Points"
    ]
)
st.sidebar.success("✅ Knowledge Base Ready")


# ================= LOAD EMBEDDINGS ================= #

embeddings = get_embeddings()


# ================= LOAD VECTORSTORE ================= #

vectorstore = load_vectorstore(embeddings)


# ================= PDF PROCESSING ================= #

if vectorstore is None and uploaded_files:

    all_docs = []

    with st.spinner("📄 Processing PDFs..."):

        for uploaded_file in uploaded_files:

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".pdf"
            ) as tmp_file:

                tmp_file.write(uploaded_file.read())

                temp_path = tmp_file.name

            docs = load_pdf(temp_path)

            all_docs.extend(docs)

        chunks = split_documents(all_docs)
        if len(chunks) == 0:
            st.error("No text could be extracted from PDFs.")
            st.stop()


        vectorstore = create_vectorstore(
            chunks,
            embeddings
        )

    st.sidebar.success("✅ Knowledge Base Ready")

else:

    if vectorstore is not None:
        pass
# ================= RETRIEVER ================= #

if vectorstore is not None:

    if st.session_state.retriever is None:

        st.session_state.vectorstore = vectorstore

        st.session_state.retriever = get_retriever(
            vectorstore
        )

    retriever = st.session_state.retriever

    llm = get_llm()


# ================= CHAT INPUT ================= #

query = st.chat_input(
    "Ask about scams, phishing, OTP frauds, cyber attacks..."
)


# ================= MAIN QUERY ================= #

if query and vectorstore is not None:

    with st.chat_message("user"):
        st.markdown(query)

    # ================= THREAT DETECTION ================= #

    threat_keywords = [
        "otp",
        "fraud",
        "scam",
        "hack",
        "phishing",
        "bank",
        "upi"
    ]

    if any(word in query.lower() for word in threat_keywords):

        st.warning(
            "⚠️ Cyber Threat Related Query Detected"
        )

    # ================= CACHE ================= #

    cached_response = get_cached_response(query)

    if cached_response:

        with st.chat_message("assistant"):
            st.markdown(cached_response)

    else:

        # ================= RETRIEVAL ================= #

        with st.spinner(
            "🔍 Searching knowledge base..."
        ):

            retrieved_docs = retriever.invoke(query)

        context = "\n\n".join(
            [
                doc.page_content
                for doc in retrieved_docs
            ]
        )

        # ================= RESPONSE MODE ================= #

        if response_mode == "Concise":

            mode_instruction = (
                "Give a concise answer."
            )

        elif response_mode == "Bullet Points":

            mode_instruction = (
                "Answer in bullet points."
            )

        else:

            mode_instruction = (
                "Give a detailed explanation."
            )

        # ================= FINAL PROMPT ================= #

        final_prompt = f"""
        {SYSTEM_PROMPT}

        {mode_instruction}

        Context:
        {context}

        Question:
        {query}
        """

        # ================= LLM RESPONSE ================= #

        with st.spinner(
            "🤖 Generating response..."
        ):

            response = llm.invoke(final_prompt)

        save_to_cache(
            query,
            response.content
        )

        # ================= ASSISTANT RESPONSE ================= #

        with st.chat_message("assistant"):

            st.markdown(response.content)

        # ================= SOURCES ================= #

        with st.expander(
            "🔍 Retrieved Intelligence Sources"
        ):

            for i, doc in enumerate(retrieved_docs):

                st.markdown(
                    f"### 📄 Source {i+1}"
                )

                st.info(
                    doc.page_content[:400]
                )

                st.divider()


# ================= EMPTY STATE ================= #

elif vectorstore is None:

    st.info(
        "📂 Upload cybersecurity PDFs to begin."
    )