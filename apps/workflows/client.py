"""Temporal client helpers for starting and querying workflows."""

from __future__ import annotations

import asyncio
from functools import lru_cache
from typing import Any, Optional, Type

from temporalio.client import Client, WorkflowHandle
from temporalio.common import WorkflowIDReusePolicy

from apps.workflows.definitions import (
    CancelOrderWorkflow,
    CreatePostsaleWorkflow,
    ModifyAddressWorkflow,
)
from packages.shared.config import get_settings


async def connect_temporal() -> Client:
    settings = get_settings()
    return await Client.connect(
        settings.temporal_host,
        namespace=settings.temporal_namespace,
    )


def _run(coro):
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures

            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                return pool.submit(asyncio.run, coro).result()
        return loop.run_until_complete(coro)
    except RuntimeError:
        return asyncio.run(coro)


async def _start_workflow(
    workflow_cls: Type,
    payload: dict[str, Any],
    workflow_id: str,
) -> dict[str, Any]:
    settings = get_settings()
    client = await connect_temporal()
    handle: WorkflowHandle = await client.start_workflow(
        workflow_cls.run,
        payload,
        id=workflow_id,
        task_queue=settings.temporal_task_queue,
        id_reuse_policy=WorkflowIDReusePolicy.REJECT_DUPLICATE,
    )
    return {
        "ok": True,
        "workflow_id": handle.id,
        "run_id": handle.result_run_id,
        "message": "工作流已启动，可用 workflow_id 查询进度",
    }


async def _describe(workflow_id: str) -> dict[str, Any]:
    client = await connect_temporal()
    handle = client.get_workflow_handle(workflow_id)
    desc = await handle.describe()
    result: Optional[Any] = None
    status = desc.status.name if desc.status else "UNKNOWN"
    if status == "COMPLETED":
        try:
            result = await handle.result()
        except Exception as exc:  # noqa: BLE001
            result = {"error": str(exc)}
    return {
        "ok": True,
        "workflow_id": workflow_id,
        "status": status,
        "result": result,
        "workflow_type": desc.workflow_type,
    }


def start_cancel_order_workflow(payload: dict[str, Any]) -> dict[str, Any]:
    return _run(_start_workflow(CancelOrderWorkflow, payload, payload["command_id"]))


def start_modify_address_workflow(payload: dict[str, Any]) -> dict[str, Any]:
    return _run(_start_workflow(ModifyAddressWorkflow, payload, payload["command_id"]))


def start_create_postsale_workflow(payload: dict[str, Any]) -> dict[str, Any]:
    return _run(_start_workflow(CreatePostsaleWorkflow, payload, payload["command_id"]))


def get_workflow_status_sync(workflow_id: str) -> dict[str, Any]:
    return _run(_describe(workflow_id))


@lru_cache
def _noop():
    return None
