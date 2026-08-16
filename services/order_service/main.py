"""Order microservice — FastAPI on :8001."""

from __future__ import annotations

from typing import Any, Optional

from fastapi import FastAPI
from pydantic import BaseModel

from services.order_service import domain

app = FastAPI(title="ECS Order Service", version="0.1.0")


class CancelBody(BaseModel):
    user_id: str


class ReceiveBody(BaseModel):
    user_id: str
    receive_id: Optional[str] = None
    receiver_name: Optional[str] = None
    receiver_phone: Optional[str] = None
    receive_province: Optional[str] = None
    receive_city: Optional[str] = None
    receive_district: Optional[str] = None
    receive_street_address: Optional[str] = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "order"}


@app.get("/orders")
def get_orders(
    user_id: str,
    filter_kind: str = "in_progress_or_completed_3d",
) -> dict[str, Any]:
    return domain.list_orders(user_id, filter_kind)  # type: ignore[arg-type]


@app.get("/orders/{order_id}")
def get_order(order_id: str) -> dict[str, Any]:
    return domain.get_order_detail(order_id)


@app.get("/users/{user_id}/addresses")
def addresses(user_id: str) -> dict[str, Any]:
    return domain.list_receive_addresses(user_id)


@app.get("/regions/provinces")
def provinces() -> dict[str, Any]:
    return domain.list_provinces()


@app.get("/regions/cities")
def cities(province: str) -> dict[str, Any]:
    return domain.list_cities(province)


@app.get("/regions/districts")
def districts(province: str, city: str) -> dict[str, Any]:
    return domain.list_districts(province, city)


@app.get("/orders/{order_id}/cancel/preview")
def cancel_preview(order_id: str, user_id: str) -> dict[str, Any]:
    return domain.preview_cancel(user_id, order_id)


@app.post("/orders/{order_id}/cancel")
def cancel(order_id: str, body: CancelBody) -> dict[str, Any]:
    return domain.cancel_order(body.user_id, order_id)


@app.put("/orders/{order_id}/receive")
def receive(order_id: str, body: ReceiveBody) -> dict[str, Any]:
    return domain.update_receive_info(
        user_id=body.user_id,
        order_id=order_id,
        receive_id=body.receive_id,
        receiver_name=body.receiver_name,
        receiver_phone=body.receiver_phone,
        receive_province=body.receive_province,
        receive_city=body.receive_city,
        receive_district=body.receive_district,
        receive_street_address=body.receive_street_address,
    )
