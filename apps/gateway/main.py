"""FastAPI conversation gateway — Scheme B (LangGraph + Temporal)."""

from __future__ import annotations

import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from apps.gateway.schemas import (
    ChatRequest,
    ChatResponse,
    HealthResponse,
    WorkflowStatusResponse,
)
from apps.orchestrator.graph import chat
from apps.workflows.client import get_workflow_status_sync
from packages.shared.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_settings()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="ECS Rebuild-B Gateway",
        description="LangGraph multi-agent + Temporal write path (Scheme B)",
        version="0.2.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(
            status="ok",
            app=settings.app_name,
            env=settings.app_env,
            scheme="B",
        )

    @app.post("/v1/chat", response_model=ChatResponse)
    def chat_endpoint(body: ChatRequest) -> ChatResponse:
        user_id = body.user_id or settings.default_user_id
        thread_id = body.thread_id or str(uuid.uuid4())
        try:
            result = chat(
                body.message,
                user_id=user_id,
                thread_id=thread_id,
            )
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=500, detail=str(exc)) from exc
        return ChatResponse(**result)

    @app.get("/v1/workflows/{workflow_id}", response_model=WorkflowStatusResponse)
    def workflow_status(workflow_id: str) -> WorkflowStatusResponse:
        try:
            data = get_workflow_status_sync(workflow_id)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        return WorkflowStatusResponse(
            ok=bool(data.get("ok", False)),
            workflow_id=workflow_id,
            status=data.get("status"),
            result=data.get("result"),
            workflow_type=data.get("workflow_type"),
            message=data.get("message"),
        )

    return app


app = create_app()
