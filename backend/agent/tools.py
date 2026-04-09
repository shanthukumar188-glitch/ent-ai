from langchain.tools import Tool

def get_tools(rag_service):

    def policy_tool(query: str):
        return rag_service.query(query, role="admin")  # role injected later

    def summarize_tool(text: str):
        return f"Summary: {text[:200]}..."

    def recommendation_tool(query: str):
        return f"Recommended policies: Leave Policy, WFH Policy, Holiday Policy"

    def comparison_tool(query: str):
        return f"Comparison result for: {query}"

    return [
        Tool(
            name="Policy Retrieval",
            func=policy_tool,
            description="Use to answer policy-related questions"
        ),
        Tool(
            name="Summarization",
            func=summarize_tool,
            description="Summarize long text"
        ),
        Tool(
            name="Recommendation",
            func=recommendation_tool,
            description="Suggest policies"
        ),
        Tool(
            name="Comparison",
            func=comparison_tool,
            description="Compare two policies"
        ),
    ]