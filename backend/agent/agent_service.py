from backend.rag.rag_service import RAGService


class AgentService:
    def __init__(self):
        self.rag = RAGService()

    def ask(self, query: str, role: str):
        return self.rag.query(query, role)