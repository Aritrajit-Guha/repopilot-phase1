"""SQLite adapter for the portable project/session/message model."""

import json
import sqlite3
from pathlib import Path

from .models import Message, Project, Session
from .repository import StorageRepository


class SQLiteRepository(StorageRepository):
    def __init__(self, database_path: str | Path):
        self.connection = sqlite3.connect(database_path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY, name TEXT NOT NULL,
                repository_path TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL, updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
                title TEXT NOT NULL, model TEXT,
                created_at TEXT NOT NULL, updated_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS sessions_project_created
                ON sessions(project_id, created_at);
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
                user_message TEXT NOT NULL, final_response TEXT NOT NULL,
                tools_used TEXT NOT NULL, files_read TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS messages_session_created
                ON messages(session_id, created_at, id);
            """
        )

    def close(self) -> None:
        self.connection.close()

    def list_projects(self) -> list[Project]:
        return [Project(**dict(row)) for row in self.connection.execute("SELECT * FROM projects ORDER BY created_at")]

    def save_project(self, project: Project) -> Project:
        self.connection.execute(
            "INSERT INTO projects VALUES (?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET name=excluded.name, repository_path=excluded.repository_path, updated_at=excluded.updated_at",
            (project.id, project.name, project.repository_path, project.created_at.isoformat(), project.updated_at.isoformat()),
        )
        self.connection.commit()
        return project

    def list_sessions(self, project_id: str) -> list[Session]:
        return [Session(**dict(row)) for row in self.connection.execute("SELECT * FROM sessions WHERE project_id=? ORDER BY created_at DESC", (project_id,))]

    def save_session(self, session: Session) -> Session:
        self.connection.execute(
            "INSERT INTO sessions VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET title=excluded.title, model=excluded.model, updated_at=excluded.updated_at",
            (session.id, session.project_id, session.title, session.model, session.created_at.isoformat(), session.updated_at.isoformat()),
        )
        self.connection.commit()
        return session

    def list_messages(self, session_id: str) -> list[Message]:
        rows = self.connection.execute("SELECT * FROM messages WHERE session_id=? ORDER BY created_at, id", (session_id,))
        return [Message(row["id"], row["session_id"], row["user_message"], row["final_response"], json.loads(row["tools_used"]), json.loads(row["files_read"]), row["created_at"]) for row in rows]

    def save_message(self, message: Message) -> Message:
        self.connection.execute(
            "INSERT INTO messages VALUES (?, ?, ?, ?, ?, ?, ?)",
            (message.id, message.session_id, message.user_message, message.final_response, json.dumps(message.tools_used), json.dumps(message.files_read), message.created_at.isoformat()),
        )
        self.connection.commit()
        return message
