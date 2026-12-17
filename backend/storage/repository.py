"""Storage boundary. Adapters translate these operations to their database."""

from abc import ABC, abstractmethod

from .models import Message, Project, Session


class StorageRepository(ABC):
    @abstractmethod
    def close(self) -> None: ...

    @abstractmethod
    def list_projects(self) -> list[Project]: ...

    @abstractmethod
    def save_project(self, project: Project) -> Project: ...

    @abstractmethod
    def list_sessions(self, project_id: str) -> list[Session]: ...

    @abstractmethod
    def save_session(self, session: Session) -> Session: ...

    @abstractmethod
    def list_messages(self, session_id: str) -> list[Message]: ...

    @abstractmethod
    def save_message(self, message: Message) -> Message: ...
