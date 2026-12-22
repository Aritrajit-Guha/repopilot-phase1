from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from database.connection import get_db
from database.repository import Repository
from services.chat_service import ChatService

router = APIRouter(tags=["chats"])

class SessionCreate(BaseModel):
    title: str = Field(default="New Chat", min_length=1, max_length=200)
class MessageCreate(BaseModel):
    user_query: str = Field(min_length=1)

def session_view(s):
    return {"id": s.id, "project_id": s.project_id, "title": s.title,
            "thread_id": s.thread_id, "created_at": s.created_at, "updated_at": s.updated_at}

@router.post("/projects/{project_id}/sessions", status_code=201)
def create_session(project_id: str, body: SessionCreate = SessionCreate(), db: Session = Depends(get_db)):
    repo = Repository(db)
    if not repo.get_project(project_id): raise HTTPException(404, "Project not found")
    return session_view(repo.create_session(project_id, body.title))

@router.get("/projects/{project_id}/sessions")
def list_sessions(project_id: str, db: Session = Depends(get_db)):
    repo = Repository(db)
    if not repo.get_project(project_id): raise HTTPException(404, "Project not found")
    return [session_view(s) for s in repo.get_sessions(project_id)]

@router.get("/sessions/{session_id}/messages")
def get_messages(session_id: str, db: Session = Depends(get_db)):
    repo = Repository(db)
    if not repo.get_session(session_id): raise HTTPException(404, "Chat session not found")
    return [{"id": m.id, "role": m.role, "content": m.content, "metadata": m.metadata_json,
             "created_at": m.created_at} for m in repo.get_messages(session_id)]

@router.post("/sessions/{session_id}/messages")
def send_message(session_id: str, body: MessageCreate, db: Session = Depends(get_db)):
    try:
        result, message = ChatService(Repository(db)).send_message(session_id, body.user_query)
    except ValueError as e: raise HTTPException(404, str(e))
    return {"message": {"id": message.id, "role": message.role, "content": message.content,
                         "metadata": message.metadata_json},
            "tools_used": result.get("tools_used", []),
            "files_read": result.get("files_read", []), "intent": result["intent"],
            "sources": result.get("sources", [])}

@router.delete("/sessions/{session_id}", status_code=204)
def delete_session(session_id: str, db: Session = Depends(get_db)):
    if not ChatService(Repository(db)).delete_session(session_id):
        raise HTTPException(404, "Chat session not found")
