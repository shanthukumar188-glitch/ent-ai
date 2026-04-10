from langchain_chroma import Chroma
from backend.rag.embeddings import get_embeddings
from langchain_groq import ChatGroq


class RAGService:
    def __init__(self):
        self.embedding = get_embeddings()

        self.db = Chroma(
            persist_directory="backend/rag/vector_store",
            embedding_function=self.embedding
        )

        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0.2
        )

    # ✅ FIXED FUNCTION (added role)
    def query(self, query: str, role: str = "Employee"):
        docs = self.db.similarity_search(query, k=6)

        print(f"🔎 Retrieved docs: {len(docs)}")

        if not docs:
            return "No relevant policy found."

        context = "\n\n".join([
            f"[Policy Extract {i+1}]\n{doc.page_content}"
            for i, doc in enumerate(docs)
        ])

        # 🔥 Role-aware prompt
        prompt = f"""
You are an expert HR assistant.

USER ROLE: {role}

STRICT RULES:
- Answer ONLY from the context
- Be precise and professional
- Adapt answer based on role:
    - Admin → full details
    - HR → operational details
    - Employee → simple explanation

CONTEXT:
{context}

QUESTION:
{query}

FORMAT:
1. Short explanation (2–3 lines)
2. Key points (bullets)
3. Important rules/conditions

FINAL ANSWER:
"""

        response = self.llm.invoke(prompt)

        return response.content