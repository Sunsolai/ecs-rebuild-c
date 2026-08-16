"""Temporal worker entrypoint: python -m apps.workflows.worker"""

from __future__ import annotations

import asyncio
import logging

from temporalio.client import Client
from temporalio.worker import Worker

from apps.workflows.activities.writes import (
    cancel_order_activity,
    create_postsale_activity,
    modify_address_activity,
)
from apps.workflows.definitions import (
    CancelOrderWorkflow,
    CreatePostsaleWorkflow,
    ModifyAddressWorkflow,
)
from packages.shared.config import get_settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ecs.workflows.worker")


async def main() -> None:
    settings = get_settings()
    client = await Client.connect(
        settings.temporal_host,
        namespace=settings.temporal_namespace,
    )
    worker = Worker(
        client,
        task_queue=settings.temporal_task_queue,
        workflows=[
            CancelOrderWorkflow,
            ModifyAddressWorkflow,
            CreatePostsaleWorkflow,
        ],
        activities=[
            cancel_order_activity,
            modify_address_activity,
            create_postsale_activity,
        ],
    )
    logger.info(
        "Worker started host=%s queue=%s",
        settings.temporal_host,
        settings.temporal_task_queue,
    )
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
