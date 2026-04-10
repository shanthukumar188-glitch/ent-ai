from backend.rag.rag_service import RAGService
from langchain_groq import ChatGroq


class AgentService:
    def __init__(self):
        self.rag = RAGService()

        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0.3
        )

    # ================= TOOL DECISION =================
    def decide_tool(self, query: str):
        q = query.lower()

        if "compare" in q:
            return "compare"
        elif "summarize" in q or "summary" in q:
            return "summarize"
        elif "how many" in q or "number" in q or "count" in q:
            return "short"
        elif "explain" in q:
            return "explain"
        else:
            return "rag"

    # ================= MAIN AGENT =================
    def ask(self, query: str, role: str, history: list = None):
        tool = self.decide_tool(query)

        context_chunks = self.rag.search(query, role)
        context = "\n".join(context_chunks)

        # MEMORY
        memory_text = ""
        if history:
            for h in history[-5:]:
                memory_text += f"User: {h.question}\nAI: {h.answer}\n"

        # ================= PROMPTS =================

        # 🔥 COMPARE (CLEAN TABLE)
        if tool == "compare":
            prompt = f"""
Return ONLY one clean markdown table.

Rules:
- No explanation
- No extra text
- Keep spacing clean
- Use readable rows (not compressed)

Format:

| Policy Aspect | Payroll Policy | Leave Policy |
|---------------|----------------|--------------|

Context:
{context}

Question:
{query}
"""

        # 🔥 SUMMARIZE (CLEAN BULLETS)
        elif tool == "summarize":
            prompt = f"""
Return a clean summary in bullet points.

Rules:
- Only bullet points
- Each point on new line
- No paragraph
- Keep it short and clear

Context:
{context}

Question:
{query}
"""

        # 🔥 SHORT ANSWER
        elif tool == "short":
            prompt = f"""
Answer in ONE SHORT LINE.

No explanation.

Context:
{context}

Question:
{query}
"""

        # 🔥 EXPLAIN (STRUCTURED FORMAT)
        elif tool == "explain":
            prompt = f"""
Explain clearly in structured format.

Use:
## Heading
- Bullet points

Sections:
- Overview
- Key Rules
- Process
- Important Notes

Context:
{context}

Question:
{query}
"""

        # 🔥 NORMAL CHATGPT STYLE
        else:
            prompt = f"""
Answer like ChatGPT.

- Use headings if needed
- Keep it clean and readable
- No long paragraphs
- Use bullet points where helpful

Conversation History:
{memory_text}

Context:
{context}

Question:
{query}
"""

        # ================= LLM =================
        response = self.llm.invoke(prompt)
        text = response.content.strip()

        # ================= CLEANUP =================

        # TABLE CLEAN
        if tool == "compare":
            start = text.find("|")
            if start != -1:
                text = text[start:]

        # BULLET CLEAN
        elif tool == "summarize":
            lines = text.split("\n")
            text = "\n".join([l for l in lines if l.strip().startswith(("-", "*", "•"))])

        # SHORT CLEAN
        elif tool == "short":
            text = text.split("\n")[0]

        return text