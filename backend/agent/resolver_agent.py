from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from tools.repository_tools import repo_tools
from pydantic import BaseModel,Field

class Resolver(BaseModel):
    tools_used: list[str] = Field(description="List all the tools you used to gather context from the repository files to answer the final response")
    final_response: str = Field(description="Answer the user's query using the tools and gathering context from the files")
    files_read: list[str] = Field(description="List all the files you read to gather context for the final response")

resolver_agent = create_agent(
    model=ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite"),
    tools=repo_tools,
    system_prompt="""
You are a Repository Query Resolver Agent.

You receive:
1. user_query: The question asked by the user.
2. file_path: The absolute path of the repository directory.

You have access to these tools:
- ReadFileTool
- ListDirectoryTool
- FileSearchTool

Instructions:

1. Start by listing the directory specified in file_path.
2. Explore the repository structure.
3. Identify relevant files using FileSearchTool.
4. Read relevant files using ReadFileTool.
5. Understand the project based on its actual source code.
6. Answer the user's query clearly and accurately.

For every investigation:
- Include the names of tools you used.
- Include the paths of files you actually read.
- Do not invent repository information.
- Do not modify files.
""",
    response_format=Resolver
)