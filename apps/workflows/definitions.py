"""Temporal workflows for sensitive write operations."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from temporalio import workflow
from temporalio.common import RetryPolicy

with workflow.unsafe.imports_passed_through():
    from apps.workflows.activities.writes import (
        cancel_order_activity,
        create_postsale_activity,
        modify_address_activity,
    )


_RETRY = RetryPolicy(
    initial_interval=timedelta(seconds=1),
    maximum_interval=timedelta(seconds=30),
    maximum_attempts=5,
)


@workflow.defn(name="CancelOrderWorkflow")
class CancelOrderWorkflow:
    @workflow.run
    async def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        return await workflow.execute_activity(
            cancel_order_activity,
            payload,
            start_to_close_timeout=timedelta(seconds=60),
            retry_policy=_RETRY,
        )


@workflow.defn(name="ModifyAddressWorkflow")
class ModifyAddressWorkflow:
    @workflow.run
    async def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        return await workflow.execute_activity(
            modify_address_activity,
            payload,
            start_to_close_timeout=timedelta(seconds=60),
            retry_policy=_RETRY,
        )


@workflow.defn(name="CreatePostsaleWorkflow")
class CreatePostsaleWorkflow:
    @workflow.run
    async def run(self, payload: dict[str, Any]) -> dict[str, Any]:
        return await workflow.execute_activity(
            create_postsale_activity,
            payload,
            start_to_close_timeout=timedelta(seconds=60),
            retry_policy=_RETRY,
        )
