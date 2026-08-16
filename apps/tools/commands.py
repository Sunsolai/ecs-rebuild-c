"""Command tools — Temporal start_* (writes executed via domain HTTP in worker)."""

from __future__ import annotations

from typing import Any, Literal, Optional
from uuid import uuid4

from langchain_core.tools import tool

from apps.workflows.client import (
    get_workflow_status_sync,
    start_cancel_order_workflow,
    start_create_postsale_workflow,
    start_modify_address_workflow,
)
from packages.clients import get_order_client
from packages.shared.commands import (
    CancelOrderCommand,
    CreatePostsaleCommand,
    ModifyAddressCommand,
)

PostsaleType = Literal["退款", "退货", "换货"]


@tool
def preview_cancel_order(user_id: str, order_id: str) -> dict[str, Any]:
    """预览取消订单（经 order_service，不写库）。确认后调用 start_cancel_order。"""
    return get_order_client().preview_cancel(user_id, order_id)


@tool
def start_cancel_order(user_id: str, order_id: str) -> dict[str, Any]:
    """启动 Temporal CancelOrderWorkflow（Worker 调 order_service 写库）。"""
    command_id = f"cancel-{order_id}-{uuid4().hex[:8]}"
    cmd = CancelOrderCommand(
        command_id=command_id, user_id=user_id, order_id=order_id
    )
    try:
        return start_cancel_order_workflow(cmd.model_dump())
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "message": f"启动取消工作流失败: {exc}"}


@tool
def start_modify_address(
    user_id: str,
    order_id: str,
    receive_id: Optional[str] = None,
    receiver_name: Optional[str] = None,
    receiver_phone: Optional[str] = None,
    receive_province: Optional[str] = None,
    receive_city: Optional[str] = None,
    receive_district: Optional[str] = None,
    receive_street_address: Optional[str] = None,
) -> dict[str, Any]:
    """启动 Temporal ModifyAddressWorkflow。"""
    command_id = f"addr-{order_id}-{uuid4().hex[:8]}"
    cmd = ModifyAddressCommand(
        command_id=command_id,
        user_id=user_id,
        order_id=order_id,
        receive_id=receive_id,
        receiver_name=receiver_name,
        receiver_phone=receiver_phone,
        receive_province=receive_province,
        receive_city=receive_city,
        receive_district=receive_district,
        receive_street_address=receive_street_address,
    )
    try:
        return start_modify_address_workflow(cmd.model_dump())
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "message": f"启动改址工作流失败: {exc}"}


@tool
def start_create_postsale(
    user_id: str,
    order_detail_id: str,
    postsale_type: PostsaleType,
    postsale_reason: str,
) -> dict[str, Any]:
    """启动 Temporal CreatePostsaleWorkflow。"""
    command_id = f"pts-{order_detail_id}-{uuid4().hex[:8]}"
    cmd = CreatePostsaleCommand(
        command_id=command_id,
        user_id=user_id,
        order_detail_id=order_detail_id,
        postsale_type=postsale_type,
        postsale_reason=postsale_reason,
    )
    try:
        return start_create_postsale_workflow(cmd.model_dump())
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "message": f"启动售后工作流失败: {exc}"}


@tool
def get_workflow_status(workflow_id: str) -> dict[str, Any]:
    """查询 Temporal 工作流状态与结果。"""
    try:
        return get_workflow_status_sync(workflow_id)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "message": f"查询失败: {exc}", "workflow_id": workflow_id}


COMMAND_TOOLS = [
    preview_cancel_order,
    start_cancel_order,
    start_modify_address,
    start_create_postsale,
    get_workflow_status,
]
