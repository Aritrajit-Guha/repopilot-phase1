from agent.resolver_agent import resolver_agent
from graph.state import RepoAgentState
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

def resolver_agent_node(state: RepoAgentState):
    previous_messages = state.get("messages", [])
    current_message = HumanMessage(
        content=f"user_query: {state['user_query']}\nfile_path: {state['file_path']}"
    )
    response = resolver_agent.invoke(
        {"messages": previous_messages + [current_message]}
    )

    result = response["structured_response"]
    return{
        "messages": response["messages"],
        "tools_used": result.tools_used,
        "final_response": result.final_response,
        "files_read": result.files_read
    }
