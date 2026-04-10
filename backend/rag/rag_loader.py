import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from backend.rag.embeddings import get_embeddings

POLICY_PATH = "storage/policies"   # ✅ FIXED


def load_and_index_policies():
    documents = []

    for root, dirs, files in os.walk(POLICY_PATH):
        for file in files:
            if file.endswith(".pdf"):
                full_path = os.path.join(root, file)

                print(f"📄 Loading: {full_path}")

                loader = PyPDFLoader(full_path)
                docs = loader.load()

                documents.extend(docs)

    if not documents:
        print("❌ No documents found")
        return

    print(f"✅ Loaded {len(documents)} pages")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(documents)

    print(f"✅ TOTAL DOCUMENT CHUNKS: {len(chunks)}")

    embedding = get_embeddings()

    db = Chroma.from_documents(
        documents=chunks,
        embedding=embedding,
        persist_directory="backend/rag/vector_store"
    )

    db.persist()

    print("🔥 RAG INDEX BUILT SUCCESSFULLY")