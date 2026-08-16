"""Postsale tools — HTTP to postsale_service."""

from __future__ import annotations

from typing import Any

from langchain_core.tools import tool

from packages.clients import get_postsale_client


@tool
def list_postsale_eligible_items(order_id: str) -> dict[str, Any]:
    """列出订单中可申请售后的明细行。"""
    return get_postsale_client().list_eligible(order_id)


@tool
def list_postsale_reasons(order_detail_id: str) -> dict[str, Any]:
    """按商品类别返回可选售后原因。"""
    return get_postsale_client().list_reasons(order_detail_id)


POSTSALE_TOOLS = [
    list_postsale_eligible_items,
    list_postsale_reasons,
]
