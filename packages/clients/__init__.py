"""HTTP clients for Scheme C domain microservices."""

from __future__ import annotations

from typing import Any, Optional

import httpx

from packages.shared.config import get_settings


class _BaseClient:
    def __init__(self, base_url: str, timeout: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, method: str, path: str, **kwargs) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        try:
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.request(method, url, **kwargs)
                resp.raise_for_status()
                return resp.json()
        except httpx.HTTPError as exc:
            return {"ok": False, "message": f"服务调用失败: {exc}"}


class OrderClient(_BaseClient):
    def list_orders(self, user_id: str, filter_kind: str = "in_progress_or_completed_3d"):
        return self._request(
            "GET",
            "/orders",
            params={"user_id": user_id, "filter_kind": filter_kind},
        )

    def get_order(self, order_id: str):
        return self._request("GET", f"/orders/{order_id}")

    def list_addresses(self, user_id: str):
        return self._request("GET", f"/users/{user_id}/addresses")

    def list_provinces(self):
        return self._request("GET", "/regions/provinces")

    def list_cities(self, province: str):
        return self._request("GET", "/regions/cities", params={"province": province})

    def list_districts(self, province: str, city: str):
        return self._request(
            "GET",
            "/regions/districts",
            params={"province": province, "city": city},
        )

    def preview_cancel(self, user_id: str, order_id: str):
        return self._request(
            "GET",
            f"/orders/{order_id}/cancel/preview",
            params={"user_id": user_id},
        )

    def cancel(self, user_id: str, order_id: str):
        return self._request(
            "POST", f"/orders/{order_id}/cancel", json={"user_id": user_id}
        )

    def update_receive(self, user_id: str, order_id: str, **fields):
        body = {"user_id": user_id, **{k: v for k, v in fields.items() if v is not None}}
        return self._request("PUT", f"/orders/{order_id}/receive", json=body)


class LogisticsClient(_BaseClient):
    def list_companies(self):
        return self._request("GET", "/companies")

    def get_tracking(self, order_id: str):
        return self._request("GET", f"/orders/{order_id}/tracking")

    def list_complaint_reasons(self, logistics_id: str):
        return self._request(
            "GET", f"/logistics/{logistics_id}/complaint-reasons"
        )

    def record_complaint(self, user_id: str, logistics_id: str, complaint: str):
        return self._request(
            "POST",
            "/complaints",
            json={
                "user_id": user_id,
                "logistics_id": logistics_id,
                "complaint": complaint,
            },
        )


class PostsaleClient(_BaseClient):
    def list_eligible(self, order_id: str):
        return self._request("GET", f"/orders/{order_id}/eligible-items")

    def list_reasons(self, order_detail_id: str):
        return self._request("GET", f"/order-details/{order_detail_id}/reasons")

    def create(
        self,
        user_id: str,
        order_detail_id: str,
        postsale_type: str,
        postsale_reason: str,
    ):
        return self._request(
            "POST",
            "/postsales",
            json={
                "user_id": user_id,
                "order_detail_id": order_detail_id,
                "postsale_type": postsale_type,
                "postsale_reason": postsale_reason,
            },
        )


class KnowledgeClient(_BaseClient):
    def search(self, query: str, user_id: Optional[str] = None):
        return self._request(
            "POST", "/search", json={"query": query, "user_id": user_id}
        )


def get_order_client() -> OrderClient:
    return OrderClient(get_settings().order_service_url)


def get_logistics_client() -> LogisticsClient:
    return LogisticsClient(get_settings().logistics_service_url)


def get_postsale_client() -> PostsaleClient:
    return PostsaleClient(get_settings().postsale_service_url)


def get_knowledge_client() -> KnowledgeClient:
    return KnowledgeClient(get_settings().knowledge_service_url)
