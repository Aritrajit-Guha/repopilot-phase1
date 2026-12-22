from database.repository import Repository
from graph.workflow import workflow
from graph.checkpointer import delete_thread


class ChatService:
    def __init__(self, repository: Repository):
        self.repository = repository

    def send_message(self, session_id: str, user_query: str):
        session = self.repository.get_session(session_id)
        if session is None:
            raise ValueError("Chat session not found")
        project = self.repository.get_project(session.project_id)
        self.repository.save_message(session_id, "user", user_query)
        result = workflow.invoke(
            {"user_query": user_query, "file_path": project.repository_path},
            config={"configurable": {"thread_id": session.thread_id}},
        )
        assistant = self.repository.save_message(
            session_id, "assistant", result["final_response"],
            {
                "intent": result["intent"],
                "sources": result.get("sources", []),
                "tools_used": result.get("tools_used", []),
                "files_read": result.get("files_read", []),
            },
        )
        return result, assistant

    def delete_session(self, session_id: str) -> bool:
        session = self.repository.get_session(session_id)
        if session is None:
            return False
        delete_thread(session.thread_id)
        return self.repository.delete_session(session_id)
