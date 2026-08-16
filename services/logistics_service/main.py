"""Logistics microservice — FastAPI on :8002."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel

from services.logistics_service import domain

app = FastAPI(title="ECS Logistics Service", version="0.1.0")


class ComplaintBody(BaseModel):
    user_id: str
    logistics_id: str
    complaint: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "logistics"}


@app.get("/companies")
def companies() -> dict[str, Any]:
    return domain.list_companies()


@app.get("/orders/{order_id}/tracking")
def tracking(order_id: str) -> dict[str, Any]:
    return domain.get_tracking(order_id)


@app.get("/logistics/{logistics_id}/complaint-reasons")
def complaint_reasons(logistics_id: str) -> dict[str, Any]:
    return domain.list_complaint_reasons(logistics_id)


@app.post("/complaints")
def complaints(body: ComplaintBody) -> dict[str, Any]:
    return domain.record_complaint(body.user_id, body.logistics_id, body.complaint)
