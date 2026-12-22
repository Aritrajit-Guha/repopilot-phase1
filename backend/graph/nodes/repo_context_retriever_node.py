from agent.repo_context_retriever_agent import resolver_agent
from graph.state import RepoAgentState
from langchain_core.messages import AIMessage, HumanMessage
from dotenv import load_dotenv

load_dotenv()

def repo_context_retriever(state: RepoAgentState):
    file_path = state.get("file_path")
    if not file_path:
        raise ValueError("A repository file_path is required for ISSUE requests.")

    current_message = HumanMessage(
        content=f"user_query: {state['analysis']}\nfile_path: {file_path}"
    )
    response = resolver_agent.invoke(
        {"messages": [current_message]}
    )

    result = response["structured_response"]
    return {
        "messages": [
            HumanMessage(content=state["user_query"]),
            AIMessage(content=result.final_response),
        ],
        "tools_used": result.tools_used,
        "final_response": result.final_response,
        "files_read": result.files_read,
        "sources": [],
    }
