from typing import Literal

from langgraph.graph import StateGraph, START, END
from graph.nodes.issue_query_analyzer_node import issue_query_analyzer
from graph.nodes.query_resolver_node import query_resolver
from graph.nodes.repo_context_retriever_node import repo_context_retriever
from graph.state import RepoAgentState
from graph.checkpointer import checkpointer


def route_by_intent(state: RepoAgentState) -> Literal["query", "issue"]:
    if state["intent"] == "QUERY":
        return "query"
    if state["intent"] == "ISSUE":
        return "issue"
    raise ValueError(f"Unexpected classified intent: {state['intent']}")


graph = StateGraph(RepoAgentState)

graph.add_node("analyze", issue_query_analyzer)
graph.add_node("query", query_resolver)
graph.add_node("issue", repo_context_retriever)

graph.add_edge(START, "analyze")
graph.add_conditional_edges(
    "analyze",
    route_by_intent,
    {"query": "query", "issue": "issue"},
)
graph.add_edge("query", END)
graph.add_edge("issue", END)


workflow = graph.compile(
    checkpointer=checkpointer
)