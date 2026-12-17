from typing_extensions import TypedDict

class RepoAgentState(TypedDict):

    user_query: str

    file_path: str

    tools_used: list[str]

    final_response: str

    files_read: list[str]