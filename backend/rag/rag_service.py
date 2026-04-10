from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.database import SessionLocal
from backend.rag.embeddings import get_embeddings


class RAGService:
    def __init__(self):
        self.db: Session = SessionLocal()
        self.embedder = get_embeddings()

    def search(self, query: str, role: str):
        # ✅ generate embedding
        embedding = self.embedder.encode(query).tolist()

        # ✅ convert to string for pgvector
        embedding_str = str(embedding)

        # ✅ SQL with role filtering + vector casting
        sql = text("""
            SELECT dc.chunk_text
            FROM vector_store.rag_embeddings re
            JOIN vector_store.document_chunks dc ON re.chunk_id = dc.id
            JOIN app.documents d ON dc.document_id = d.id
            WHERE d.is_active = TRUE
            AND (
                :role = 'Admin'
                OR (:role = 'HR' AND d.category = 'hr')
                OR (:role = 'Employee' AND d.category = 'general')
            )
            ORDER BY re.embedding <-> CAST(:embedding AS vector)
            LIMIT 5
        """)

        results = self.db.execute(sql, {
            "embedding": embedding_str,
            "role": role
        }).fetchall()

        return [r[0] for r in results]