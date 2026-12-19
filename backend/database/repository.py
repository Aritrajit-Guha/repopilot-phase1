
from sqlalchemy import select
from sqlalchemy.orm import Session as DBSession

from .model import Project, ChatSession, Message, utc_now


class Repository:
    def __init__(self, db: DBSession):
        self.db = db

    # =====================================
    # PROJECT OPERATIONS
    # =====================================

    def create_project(self, name: str, repository_path: str) -> Project:
        project = Project(
            name=name,
            repository_path=repository_path,
        )

        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)

        return project

    def get_projects(self) -> list[Project]:
        statement = (
            select(Project)
            .order_by(Project.updated_at.desc())
        )

        return list(self.db.scalars(statement).all())

    def get_project(self, project_id: str) -> Project | None:
        return self.db.get(Project, project_id)

    def delete_project(self, project_id: str) -> bool:
        project = self.get_project(project_id)

        if project is None:
            return False

        self.db.delete(project)
        self.db.commit()

        return True

    def get_project_for_session(self, project_id: str, session_id: str) -> ChatSession | None:
        session = self.get_session(session_id)
        return session if session and session.project_id == project_id else None

    # =====================================
    # CHAT SESSION OPERATIONS
    # =====================================

    def create_session(
        self,
        project_id: str,
        title: str = "New Chat",
    ) -> ChatSession:

        project = self.get_project(project_id)

        if project is None:
            raise ValueError("Project not found")

        chat_session = ChatSession(
            project_id=project_id,
            title=title,
        )

        self.db.add(chat_session)
        self.db.commit()
        self.db.refresh(chat_session)

        return chat_session

    def get_sessions(self, project_id: str) -> list[ChatSession]:
        statement = (
            select(ChatSession)
            .where(ChatSession.project_id == project_id)
            .order_by(ChatSession.updated_at.desc())
        )

        return list(self.db.scalars(statement).all())

    def get_session(self, session_id: str) -> ChatSession | None:
        return self.db.get(ChatSession, session_id)

    def update_session_title(
        self,
        session_id: str,
        title: str,
    ) -> ChatSession | None:

        chat_session = self.get_session(session_id)

        if chat_session is None:
            return None

        chat_session.title = title
        chat_session.updated_at = utc_now()

        self.db.commit()
        self.db.refresh(chat_session)

        return chat_session

    def delete_session(self, session_id: str) -> bool:
        chat_session = self.get_session(session_id)

        if chat_session is None:
            return False

        self.db.delete(chat_session)
        self.db.commit()

        return True

    # =====================================
    # MESSAGE OPERATIONS
    # =====================================

    def save_message(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: dict | None = None,
    ) -> Message:

        chat_session = self.get_session(session_id)

        if chat_session is None:
            raise ValueError("Chat session not found")

        message = Message(
            session_id=session_id,
            role=role,
            content=content,
            metadata_json=metadata,
        )

        # Update the session's activity timestamp.
        chat_session.updated_at = utc_now()

        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)

        return message

    def get_messages(self, session_id: str) -> list[Message]:
        statement = (
            select(Message)
            .where(Message.session_id == session_id)
            .order_by(Message.created_at.asc(), Message.id.asc())
        )

        return list(self.db.scalars(statement).all())
