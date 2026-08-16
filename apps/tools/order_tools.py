"""Order tools — HTTP to order_service (Scheme C)."""

from __future__ import annotations

from typing import Any, Literal, Optional

from langchain_core.tools import tool

from packages.clients import get_order_client

FilterKind = Literal[
    "in_progress_or_completed_3d",
    "before_shipped",
    "before_delivered",
    "shipped",
    "shipped_or_delivered",
    "after_delivered",
]


@tool
def list_orders(
    user_id: str,
    filter_kind: FilterKind = "in_progress_or_completed_3d",
) -> dict[str, Any]:
    """按业务场景列出用户订单。"""
    return get_order_client().list_orders(user_id, filter_kind)


@tool
def get_order_detail(order_id: str) -> dict[str, Any]:
    """查询订单详情。"""
    return get_order_client().get_order(order_id)


@tool
def list_receive_addresses(user_id: str) -> dict[str, Any]:
    """列出用户已有收货地址。"""
    return get_order_client().list_addresses(user_id)


@tool
def list_provinces() -> dict[str, Any]:
    """列出可选省份。"""
    return get_order_client().list_provinces()


@tool
def list_cities(province: str) -> dict[str, Any]:
    """按省列出城市。"""
    return get_order_client().list_cities(province)


@tool
def list_districts(province: str, city: str) -> dict[str, Any]:
    """按省市列出区县。"""
    return get_order_client().list_districts(province, city)


ORDER_TOOLS = [
    list_orders,
    get_order_detail,
    list_receive_addresses,
    list_provinces,
    list_cities,
    list_districts,
]
