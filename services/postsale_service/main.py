"""Postsale microservice — FastAPI on :8003."""

from __future__ import annotations

from typing import Any, Literal

from fastapi import FastAPI
from pydantic import BaseModel

from services.postsale_service import domain

app = FastAPI(title="ECS Postsale Service", version="0.1.0")

PostsaleType = Literal["退款", "退货", "换货"]


class CreatePostsaleBody(BaseModel):
    user_id: str
    order_detail_id: str
    postsale_type: PostsaleType
    postsale_reason: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "postsale"}


@app.get("/orders/{order_id}/eligible-items")
def eligible(order_id: str) -> dict[str, Any]:
    return domain.list_eligible_items(order_id)


@app.get("/order-details/{order_detail_id}/reasons")
def reasons(order_detail_id: str) -> dict[str, Any]:
    return domain.list_reasons(order_detail_id)


@app.post("/postsales")
def create(body: CreatePostsaleBody) -> dict[str, Any]:
    return domain.create_postsale(
        body.user_id,
        body.order_detail_id,
        body.postsale_type,
        body.postsale_reason,
    )
