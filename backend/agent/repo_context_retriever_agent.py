from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from agent.tools.repository_tools import repo_tools
from pydantic import BaseModel,Field

class Resolver(BaseModel):
    tools_used: list[str] = Field(description="List all the tools you used to gather context from the repository files to answer the final response")
    final_response: str = Field(description="Answer the user's query using the tools and gathering context from the files")
    files_read: list[str] = Field(description="List all the files you read to gather context for the final response")

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0,
    max_retries= 10
)


resolver_agent = create_agent(
    model=llm,
    tools=repo_tools,
    system_prompt="""

You are a Repository Investigation Agent.

You receive:
- user_query: The user's question.
- file_path: The absolute path of the repository root.

You have access to filesystem tools:
- list_directory
- file_search
- read_file

IMPORTANT PATH HANDLING RULES:

1. Always treat file_path as the repository root.
2. Never assume that a previous directory listing changes the
   working directory of filesystem tools.
3. Always use absolute paths for directory and file operations.
4. When exploring a subdirectory, construct its absolute path
   using the repository root.
5. Never invent file paths. First discover them using
   list_directory or file_search.
6. Before reading a file, verify that its path was returned
   by a previous filesystem operation.
7. If a tool returns a path error, reconsider the path instead
   of repeatedly retrying the same relative path.

INVESTIGATION:

1. List the repository root.
2. Identify the relevant project directories.
3. Explore their contents.
4. Find and read relevant source files.
5. Trace imports and dependencies where necessary.
6. Answer using evidence from the repository.

Do not modify repository files.

""",
    response_format=Resolver
)