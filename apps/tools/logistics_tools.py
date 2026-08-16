"""Logistics tools — HTTP to logistics_service."""

from __future__ import annotations

from typing import Any

from langchain_core.tools import tool

from packages.clients import get_logistics_client


@tool
def list_logistics_companies() -> dict[str, Any]:
    """列出平台支持的快递公司。"""
    return get_logistics_client().list_companies()


@tool
def get_logistics_info(order_id: str) -> dict[str, Any]:
    """根据订单 ID 查询物流轨迹。"""
    return get_logistics_client().get_tracking(order_id)


@tool
def list_logistics_complaint_reasons(logistics_id: str) -> dict[str, Any]:
    """按物流状态返回常见投诉原因选项。"""
    return get_logistics_client().list_complaint_reasons(logistics_id)


@tool
def record_logistics_complaint(
    user_id: str,
    logistics_id: str,
    complaint: str,
) -> dict[str, Any]:
    """提交物流投诉记录。"""
    return get_logistics_client().record_complaint(user_id, logistics_id, complaint)


LOGISTICS_TOOLS = [
    list_logistics_companies,
    get_logistics_info,
    list_logistics_complaint_reasons,
    record_logistics_complaint,
]
