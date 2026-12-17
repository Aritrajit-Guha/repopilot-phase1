from agent.resolver_agent import resolver_agent
from graph.state import RepoAgentState
from dotenv import load_dotenv

load_dotenv()

def resolver_agent_node(state: RepoAgentState):
    response = resolver_agent.invoke(
        {'messages':[
            {"role":"user",
             "content": f"""user_query: {state['user_query']}
                          file_path: {state['file_path']}"""}
            ]
        }
    )

    result = response["structured_response"]
    return{
        "tools_used": result.tools_used,
        "final_response": result.final_response,
        "files_read": result.files_read
    }