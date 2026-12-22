from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

load_dotenv(Path(__file__).with_name(".env"))

from graph.workflow import workflow
from database.connection import init_db
from routes.projects import router as projects_router
from routes.chats import router as chats_router


class WorkflowRequest(BaseModel):
    user_query: str = Field(min_length=1)
    file_path: str | None = Field(default=None, min_length=1)


class WorkflowResponse(BaseModel):
    intent: Literal["QUERY", "ISSUE"]
    final_response: str
    sources: list[str] = Field(default_factory=list)
    tools_used: list[str] = Field(default_factory=list)
    files_read: list[str] = Field(default_factory=list)


app = FastAPI(title="RepoPilot Backend")
init_db()
app.include_router(projects_router)
app.include_router(chats_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["null"],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$",
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/invoke", response_model=WorkflowResponse)
def invoke_workflow(request: WorkflowRequest) -> WorkflowResponse:
    try:
        result = workflow.invoke(
            {
                "user_query": request.user_query,
                "file_path": request.file_path,
            }
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    return WorkflowResponse(
        intent=result["intent"],
        final_response=result["final_response"],
        sources=result.get("sources", []),
        tools_used=result.get("tools_used", []),
        files_read=result.get("files_read", []),
    )


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
