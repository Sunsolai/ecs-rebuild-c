"""Knowledge microservice — GraphRAG on :8004."""

from __future__ import annotations

import asyncio
from typing import Any, Optional

from fastapi import FastAPI
from pydantic import BaseModel

from apps.knowledge.graphrag import get_graphrag_service

app = FastAPI(title="ECS Knowledge Service", version="0.1.0")


class SearchBody(BaseModel):
    query: str
    user_id: Optional[str] = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "knowledge"}


@app.post("/search")
def search(body: SearchBody) -> dict[str, Any]:
    service = get_graphrag_service()
    return asyncio.run(service.search(body.query, user_id=body.user_id))
