"""Temporal activities — call Order/Postsale HTTP APIs (Scheme C)."""

from __future__ import annotations

from typing import Any

from temporalio import activity

from packages.clients import get_order_client, get_postsale_client
from packages.shared.commands import (
    CancelOrderCommand,
    CreatePostsaleCommand,
    ModifyAddressCommand,
)


@activity.defn(name="cancel_order_activity")
def cancel_order_activity(payload: dict[str, Any]) -> dict[str, Any]:
    cmd = CancelOrderCommand.model_validate(payload)
    return get_order_client().cancel(cmd.user_id, cmd.order_id)


@activity.defn(name="modify_address_activity")
def modify_address_activity(payload: dict[str, Any]) -> dict[str, Any]:
    cmd = ModifyAddressCommand.model_validate(payload)
    return get_order_client().update_receive(
        user_id=cmd.user_id,
        order_id=cmd.order_id,
        receive_id=cmd.receive_id,
        receiver_name=cmd.receiver_name,
        receiver_phone=cmd.receiver_phone,
        receive_province=cmd.receive_province,
        receive_city=cmd.receive_city,
        receive_district=cmd.receive_district,
        receive_street_address=cmd.receive_street_address,
    )


@activity.defn(name="create_postsale_activity")
def create_postsale_activity(payload: dict[str, Any]) -> dict[str, Any]:
    cmd = CreatePostsaleCommand.model_validate(payload)
    return get_postsale_client().create(
        cmd.user_id,
        cmd.order_detail_id,
        cmd.postsale_type,
        cmd.postsale_reason,
    )
