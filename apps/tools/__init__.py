"""Domain tools package (Scheme B: reads + Temporal commands)."""

from apps.tools.commands import (
    COMMAND_TOOLS,
    get_workflow_status,
    start_cancel_order,
    start_create_postsale,
    start_modify_address,
    preview_cancel_order,
)
from apps.tools.logistics_tools import LOGISTICS_TOOLS
from apps.tools.order_tools import ORDER_TOOLS
from apps.tools.postsale_tools import POSTSALE_TOOLS

ORDER_AGENT_TOOLS = [
    *ORDER_TOOLS,
    preview_cancel_order,
    start_cancel_order,
    start_modify_address,
    get_workflow_status,
]

POSTSALE_AGENT_TOOLS = [
    *POSTSALE_TOOLS,
    start_create_postsale,
    get_workflow_status,
]

__all__ = [
    "ORDER_TOOLS",
    "LOGISTICS_TOOLS",
    "POSTSALE_TOOLS",
    "COMMAND_TOOLS",
    "ORDER_AGENT_TOOLS",
    "POSTSALE_AGENT_TOOLS",
]
