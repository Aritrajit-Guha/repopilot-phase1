from typing import Annotated
from typing_extensions import TypedDict
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

class RepoAgentState(TypedDict):

    user_query: str

    file_path: str

    messages: Annotated[list[AnyMessage], add_messages]

    tools_used: list[str]

    final_response: str

    files_read: list[str]
