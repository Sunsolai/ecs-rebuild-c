"""Smoke tests that do not require Temporal/MySQL."""

from apps.gateway.main import create_app
from apps.orchestrator.state import AgentState
from packages.shared.commands import CancelOrderCommand


def test_health_scheme_b():
    app = create_app()
    assert "Scheme B" in app.description or "Temporal" in app.description
    assert app.title == "ECS Rebuild-B Gateway"


def test_agent_state_typing():
    state: AgentState = {
        "messages": [],
        "user_id": "1",
        "thread_id": "t1",
        "next_agent": None,
    }
    assert state["user_id"] == "1"


def test_cancel_command_dto():
    cmd = CancelOrderCommand(
        command_id="cancel-1", user_id="1", order_id="ord1"
    )
    assert cmd.order_id == "ord1"
