from langchain_community.vectorstores import Chroma
from backend.rag.embeddings import get_embeddings
from langchain_groq import ChatGroq


class RAGService:
    def __init__(self):
        self.db = Chroma(
            persist_directory="backend/rag/chroma_db",
            embedding_function=get_embeddings()
        )

        # ✅ WORKING MODEL
        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0.2
        )

    def query(self, query: str, role: str):
        # 🔎 Step 1: Retrieve relevant docs
        docs = self.db.similarity_search(query, k=5)

        print("🔎 Retrieved docs:", len(docs))

        if not docs:
            return "I couldn't find any relevant policy information."

        # 🔥 Step 2: Build clean context
        context = "\n\n".join([doc.page_content for doc in docs])

        # 🔥 Step 3: STRONG PROMPT (CRITICAL FIX)
        prompt = f"""
You are an intelligent HR policy assistant.

Your job:
- Answer ONLY using the provided context
- Do NOT say "no policy found" if context exists
- Extract actual rules and explain clearly
- Give clean, professional answers like ChatGPT

FORMAT:
- Short introduction
- Bullet points if needed
- Clear explanation

CONTEXT:
{context}

QUESTION:
{query}

ANSWER:
"""

        # 🔥 Step 4: LLM call
        response = self.llm.invoke(prompt)

        answer = response.content.strip()

        # 🧹 Step 5: Clean formatting
        answer = answer.replace("**", "")
        answer = answer.replace("\n\n\n", "\n\n")

        return answer