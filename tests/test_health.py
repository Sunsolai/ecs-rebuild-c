"""Smoke tests — no MySQL/Temporal required."""

from apps.gateway.main import create_app
from packages.clients import OrderClient
from packages.shared.commands import CancelOrderCommand
from packages.shared.config import get_settings


def test_health_scheme_c():
    app = create_app()
    assert app.title == "ECS Rebuild-C Gateway"
    assert "Scheme C" in app.description or "microservices" in app.description


def test_settings_service_urls():
    s = get_settings()
    assert s.app_name == "ecs-rebuild-c"
    assert "8001" in s.order_service_url


def test_order_client_base():
    client = OrderClient("http://127.0.0.1:8001")
    assert client.base_url == "http://127.0.0.1:8001"


def test_cancel_command_dto():
    cmd = CancelOrderCommand(command_id="c1", user_id="1", order_id="o1")
    assert cmd.order_id == "o1"
