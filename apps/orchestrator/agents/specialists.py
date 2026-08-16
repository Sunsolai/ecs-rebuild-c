"""Specialist agents — Scheme C (tools call domain HTTP services)."""

from __future__ import annotations

from langchain_core.messages import SystemMessage
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from apps.orchestrator.llm import build_chat_model
from apps.orchestrator.state import AgentState
from apps.tools import (
    LOGISTICS_TOOLS,
    ORDER_AGENT_TOOLS,
    POSTSALE_AGENT_TOOLS,
)
from packages.clients import get_knowledge_client
from packages.shared.config import get_settings


def _user_context(state: AgentState) -> str:
    return (
        f"当前会话 user_id={state.get('user_id')}。"
        "业务读写经领域微服务；写操作确认后调用 start_*（Temporal）。"
        "用简洁中文回复。"
    )


def _run_react(agent, state: AgentState, system: str) -> dict:
    messages = [
        SystemMessage(content=system + "\n" + _user_context(state)),
        *list(state["messages"]),
    ]
    result = agent.invoke({"messages": messages})
    new_messages = result["messages"][len(messages) :]
    if not new_messages:
        new_messages = result["messages"][-1:]
    return {"messages": new_messages, "next_agent": "FINISH"}


ORDER_SYSTEM = (
    "你是订单专家（Scheme C）。经 order_service 查询/预览；"
    "取消与改址经 Temporal → order_service 写库。"
)

LOGISTICS_SYSTEM = (
    "你是物流专家。经 logistics_service 查快递、轨迹与投诉。"
)

POSTSALE_SYSTEM = (
    "你是售后专家。经 postsale_service 选明细与原因；"
    "提交经 Temporal → postsale_service。"
)

KNOWLEDGE_SYSTEM = (
    "你是商品知识专家。经 knowledge_service 检索后作答，勿编造。"
)

CHITCHAT_SYSTEM = (
    "你是电商客服闲聊助手。简短礼貌，并引导订单/物流/售后/商品问题。"
)


@tool
def search_product_knowledge(query: str, user_id: str = "") -> dict:
    """检索商品知识图谱（经 knowledge_service）。"""
    settings = get_settings()
    if not settings.knowledge_enabled:
        return {"ok": False, "message": "知识检索未启用", "documents": []}
    return get_knowledge_client().search(query, user_id=user_id or None)


def build_order_agent():
    return create_react_agent(build_chat_model(), ORDER_AGENT_TOOLS)


def build_logistics_agent():
    return create_react_agent(build_chat_model(), LOGISTICS_TOOLS)


def build_postsale_agent():
    return create_react_agent(build_chat_model(), POSTSALE_AGENT_TOOLS)


def build_knowledge_agent():
    return create_react_agent(build_chat_model(), [search_product_knowledge])


_order_agent = None
_logistics_agent = None
_postsale_agent = None
_knowledge_agent = None


def order_node(state: AgentState) -> dict:
    global _order_agent
    if _order_agent is None:
        _order_agent = build_order_agent()
    return _run_react(_order_agent, state, ORDER_SYSTEM)


def logistics_node(state: AgentState) -> dict:
    global _logistics_agent
    if _logistics_agent is None:
        _logistics_agent = build_logistics_agent()
    return _run_react(_logistics_agent, state, LOGISTICS_SYSTEM)


def postsale_node(state: AgentState) -> dict:
    global _postsale_agent
    if _postsale_agent is None:
        _postsale_agent = build_postsale_agent()
    return _run_react(_postsale_agent, state, POSTSALE_SYSTEM)


def knowledge_node(state: AgentState) -> dict:
    global _knowledge_agent
    if _knowledge_agent is None:
        _knowledge_agent = build_knowledge_agent()
    return _run_react(_knowledge_agent, state, KNOWLEDGE_SYSTEM)


def chitchat_node(state: AgentState) -> dict:
    llm = build_chat_model(temperature=0.7)
    reply = llm.invoke(
        [
            SystemMessage(content=CHITCHAT_SYSTEM),
            *list(state["messages"])[-6:],
        ]
    )
    return {"messages": [reply], "next_agent": "FINISH"}
