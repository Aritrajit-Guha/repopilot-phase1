from langchain_community.tools.file_management import(
    ReadFileTool,
    ListDirectoryTool,
    FileSearchTool
)

repo_tools = [
        ReadFileTool(),
        ListDirectoryTool(),
        FileSearchTool()
        ]