from langchain_text_splitters import RecursiveCharacterTextSplitter
import streamlit as st


def split_documents(documents):

    if not documents:

        st.error("No readable text found in PDFs.")
        st.stop()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=250
    )

    chunks = splitter.split_documents(documents)

    return chunks