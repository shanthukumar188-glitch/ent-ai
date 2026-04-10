import os
from backend.database import SessionLocal
from backend.rag.embeddings import get_embeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from PyPDF2 import PdfReader
from sqlalchemy import text
import uuid

def get_category_from_path(path):
    path = path.lower()

    if "hr" in path:
        return "hr"
    elif "admin" in path:
        return "admin"
    else:
        return "general"


def load_to_pgvector():
    db = SessionLocal()
    embedder = get_embeddings()

    base_path = "storage/policies"

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    for root, _, files in os.walk(base_path):
        for file in files:
            if not file.endswith(".pdf"):
                continue

            full_path = os.path.join(root, file)

            print(f"📄 {full_path}")

            category = get_category_from_path(full_path)

            # 👉 INSERT DOCUMENT
            doc_id = str(uuid.uuid4())

            db.execute(text("""
                INSERT INTO app.documents (id, file_name, file_path, category)
                VALUES (:id, :name, :path, :cat)
                ON CONFLICT (file_path) DO NOTHING
            """), {
                "id": doc_id,
                "name": file,
                "path": full_path,
                "cat": category
            })

            # 👉 READ PDF
            reader = PdfReader(full_path)
            text_data = ""

            for page in reader.pages:
                text_data += page.extract_text() or ""

            chunks = splitter.split_text(text_data)

            for i, chunk in enumerate(chunks):
                chunk_id = str(uuid.uuid4())

                # INSERT CHUNK
                db.execute(text("""
                    INSERT INTO vector_store.document_chunks
                    (id, document_id, chunk_index, chunk_text)
                    VALUES (:id, :doc_id, :idx, :text)
                """), {
                    "id": chunk_id,
                    "doc_id": doc_id,
                    "idx": i,
                    "text": chunk
                })

                embedder = get_embeddings()
                embedding = embedder.encode(chunk).tolist()

                db.execute(text("""
                    INSERT INTO vector_store.rag_embeddings
                    (id, chunk_id, embedding)
                    VALUES (:id, :chunk_id, :embedding)
                """), {
                    "id": str(uuid.uuid4()),
                    "chunk_id": chunk_id,
                    "embedding": embedding
                })

    db.commit()
    print("✅ PGVECTOR INDEXING COMPLETE")