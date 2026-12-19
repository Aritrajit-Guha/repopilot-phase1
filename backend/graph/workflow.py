from langgraph.graph import StateGraph, START, END
from graph.nodes.resolver_agent_node import resolver_agent_node
from graph.state import RepoAgentState
from graph.checkpointer import checkpointer


graph = StateGraph(RepoAgentState)

graph.add_node("resolve",resolver_agent_node)

graph.add_edge(START,"resolve")
graph.add_edge("resolve",END)



workflow = graph.compile(
    checkpointer=checkpointer
)