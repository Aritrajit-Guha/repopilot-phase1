"""Database-independent records shared by storage implementations."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Project:
    id: str
    name: str
    repository_path: str
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class Session:
    id: str
    project_id: str
    title: str
    model: str | None
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class Message:
    id: str
    session_id: str
    user_message: str
    final_response: str
    tools_used: list[str]
    files_read: list[str]
    created_at: datetime
