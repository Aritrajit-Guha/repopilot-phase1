from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from database.connection import get_db
from database.repository import Repository

router = APIRouter(prefix="/projects", tags=["projects"])

class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    repository_path: str = Field(min_length=1)

def project_view(p):
    return {"id": p.id, "name": p.name, "repository_path": p.repository_path,
            "created_at": p.created_at, "updated_at": p.updated_at}

@router.post("", status_code=201)
def create_project(body: ProjectCreate, db: Session = Depends(get_db)):
    return project_view(Repository(db).create_project(body.name, body.repository_path))

@router.get("")
def list_projects(db: Session = Depends(get_db)):
    return [project_view(p) for p in Repository(db).get_projects()]

@router.get("/{project_id}")
def get_project(project_id: str, db: Session = Depends(get_db)):
    project = Repository(db).get_project(project_id)
    if not project: raise HTTPException(404, "Project not found")
    return project_view(project)

@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: str, db: Session = Depends(get_db)):
    repo = Repository(db)
    if not repo.get_project(project_id): raise HTTPException(404, "Project not found")
    for session in repo.get_sessions(project_id):
        from services.chat_service import ChatService
        ChatService(repo).delete_session(session.id)
    repo.delete_project(project_id)
