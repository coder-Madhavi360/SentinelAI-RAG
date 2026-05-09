from langchain_community.vectorstores import FAISS
import os

DB_FAISS_PATH = "vectorstore/db_faiss"


def create_vectorstore(chunks, embeddings):

    vectorstore = FAISS.from_documents(
        chunks,
        embeddings
    )

    vectorstore.save_local(DB_FAISS_PATH)

    return vectorstore


def load_vectorstore(embeddings):

    if os.path.exists(DB_FAISS_PATH):

        vectorstore = FAISS.load_local(
            DB_FAISS_PATH,
            embeddings,
            allow_dangerous_deserialization=True
        )

        return vectorstore

    return None