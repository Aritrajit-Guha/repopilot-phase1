from agent.query_resolver_agent import query_resolver_agent
from graph.state import RepoAgentState
from langchain_core.messages import AIMessage, HumanMessage


def query_resolver(state: RepoAgentState):
    response = query_resolver_agent.invoke(
        {
            "messages": [
                HumanMessage(content=state["analysis"]),
            ]
        }
    )

    result = response["structured_response"]
    return {
        "messages": [
            HumanMessage(content=state["user_query"]),
            AIMessage(content=result.final_response),
        ],
        "final_response": result.final_response,
        "sources": result.sources,
        "tools_used": [],
        "files_read": [],
    }