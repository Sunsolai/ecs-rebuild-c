"""Command DTOs for Scheme B Temporal write path."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


PostsaleType = Literal["退款", "退货", "换货"]


class CancelOrderCommand(BaseModel):
    command_id: str = Field(..., description="Idempotency key / workflow id")
    user_id: str
    order_id: str


class ModifyAddressCommand(BaseModel):
    command_id: str
    user_id: str
    order_id: str
    receive_id: Optional[str] = None
    receiver_name: Optional[str] = None
    receiver_phone: Optional[str] = None
    receive_province: Optional[str] = None
    receive_city: Optional[str] = None
    receive_district: Optional[str] = None
    receive_street_address: Optional[str] = None


class CreatePostsaleCommand(BaseModel):
    command_id: str
    user_id: str
    order_detail_id: str
    postsale_type: PostsaleType
    postsale_reason: str


class WorkflowResult(BaseModel):
    ok: bool
    message: str
    workflow_id: str
    data: Optional[dict] = None
