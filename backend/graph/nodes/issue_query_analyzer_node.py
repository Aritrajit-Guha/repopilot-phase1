from agent.issue_query_analyzer_agent import issue_query_analyzer_agent
from graph.state import RepoAgentState
from langchain_core.messages import HumanMessage


def issue_query_analyzer(state: RepoAgentState):
    messages = state.get("messages", [])
    response = issue_query_analyzer_agent.invoke(
        {
            "messages": [
                *messages,
                HumanMessage(content=state["user_query"]),
            ]
        }
    )

    result = response["structured_response"]
    return {
        "intent": result.intent,
        "analysis": result.analysis,
    }