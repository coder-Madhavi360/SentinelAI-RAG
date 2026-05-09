from langchain_community.document_loaders import PyPDFLoader


def load_pdf(file_path):

    loader = PyPDFLoader(file_path)

    documents = loader.load()

    cleaned_docs = []

    for doc in documents:

        if doc.page_content.strip():

            cleaned_docs.append(doc)

    return cleaned_docs