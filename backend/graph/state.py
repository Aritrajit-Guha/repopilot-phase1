from typing import Annotated, Literal
from typing_extensions import NotRequired, TypedDict
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

class RepoAgentState(TypedDict):

    user_query: str

    file_path: NotRequired[str | None]

    messages: Annotated[list[AnyMessage], add_messages]

    final_response: str

    intent: NotRequired[Literal["QUERY", "ISSUE"]]

    analysis: NotRequired[str]

    sources: NotRequired[list[str]]

    tools_used: NotRequired[list[str]]

    files_read: NotRequired[list[str]]
