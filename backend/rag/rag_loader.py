import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from backend.rag.embeddings import get_embeddings


POLICY_FOLDER = "storage/policies"   # ✅ FIXED


def load_and_index_policies():
    documents = []

    for root, dirs, files in os.walk(POLICY_FOLDER):
        for file in files:
            if file.endswith(".pdf"):
                path = os.path.join(root, file)
                print(f"📄 Loading: {path}")

                loader = PyPDFLoader(path)
                documents.extend(loader.load())

    if not documents:
        print("❌ No documents found")
        return

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)

    print(f"✅ TOTAL CHUNKS: {len(chunks)}")

    db = Chroma.from_documents(
        chunks,
        embedding=get_embeddings(),
        persist_directory="backend/rag/chroma_db"
    )

    db.persist()
    print("🔥 INDEXING COMPLETE")