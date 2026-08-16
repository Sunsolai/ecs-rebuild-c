"""Order domain logic (MySQL) — used only by order_service."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Literal, Optional
from uuid import uuid4

from sqlalchemy import and_, func, or_
from sqlalchemy.orm import joinedload

from packages.shared.db.models import OrderInfo, OrderStatus, Postsale, ReceiveInfo, Region
from packages.shared.db.session import SessionLocal

FilterKind = Literal[
    "in_progress_or_completed_3d",
    "before_shipped",
    "before_delivered",
    "shipped",
    "shipped_or_delivered",
    "after_delivered",
]


def _order_filter(user_id: str, kind: FilterKind):
    base = OrderInfo.user_id == user_id
    match kind:
        case "shipped":
            return and_(base, OrderInfo.order_status == "已发货")
        case "shipped_or_delivered":
            return and_(base, OrderInfo.order_status.in_(["已发货", "已签收"]))
        case "in_progress_or_completed_3d":
            return and_(
                base,
                OrderInfo.order_status != "已取消",
                or_(
                    OrderInfo.order_status != "已完成",
                    OrderInfo.complete_time > datetime.now() - timedelta(days=3),
                ),
            )
        case "before_delivered":
            return and_(
                base,
                OrderInfo.order_status != "已取消",
                OrderStatus.status_code <= 320,
            )
        case "before_shipped":
            return and_(
                base,
                OrderInfo.order_status != "已取消",
                OrderStatus.status_code <= 310,
            )
        case "after_delivered":
            return and_(
                base,
                OrderInfo.order_status != "已取消",
                OrderStatus.status_code >= 330,
            )
        case _:
            return and_(base, OrderInfo.order_status != "已取消")


def list_orders(user_id: str, filter_kind: FilterKind = "in_progress_or_completed_3d") -> dict[str, Any]:
    with SessionLocal() as session:
        orders = (
            session.query(OrderInfo)
            .join(OrderInfo.order_status_)
            .options(joinedload(OrderInfo.order_detail))
            .filter(_order_filter(user_id, filter_kind))
            .all()
        )
        items = [
            {
                "order_id": o.order_id,
                "order_status": o.order_status,
                "items": [f"{d.sku_name} × {d.sku_count}" for d in o.order_detail],
            }
            for o in orders
        ]
    if not items:
        return {"ok": False, "message": "未查询到符合条件的订单", "orders": []}
    return {"ok": True, "count": len(items), "orders": items}


def get_order_detail(order_id: str) -> dict[str, Any]:
    with SessionLocal() as session:
        order = (
            session.query(OrderInfo)
            .options(joinedload(OrderInfo.order_detail))
            .options(joinedload(OrderInfo.logistics))
            .options(joinedload(OrderInfo.receive))
            .options(joinedload(OrderInfo.order_status_))
            .filter_by(order_id=order_id)
            .first()
        )
        if not order:
            return {"ok": False, "message": f"订单不存在: {order_id}"}

        lines = []
        total_amount = discount = final = 0.0
        for d in order.order_detail:
            lines.append(
                {
                    "sku_name": d.sku_name,
                    "sku_count": d.sku_count,
                    "total_amount": float(d.total_amount),
                    "discount_amount": float(d.discount_amount or 0),
                    "final_amount": float(d.final_amount),
                }
            )
            total_amount += float(d.total_amount)
            discount += float(d.discount_amount or 0)
            final += float(d.final_amount)

        receive = {
            "name": order.receive.receiver_name,
            "phone": order.receive.receiver_phone,
            "address": (
                f"{order.receive.receive_province}"
                f"{order.receive.receive_city}"
                f"{order.receive.receive_district}"
                f"{order.receive.receive_street_address}"
            ),
        }
        logistics_tip = None
        if order.logistics:
            tracking = order.logistics[0].logistics_tracking or ""
            logistics_tip = tracking.splitlines()[-1] if tracking else None

        postsale_summary = []
        if order.order_status_.status_code >= 400:
            detail_ids = [d.order_detail_id for d in order.order_detail]
            subquery = (
                session.query(
                    Postsale.order_detail_id,
                    func.max(Postsale.create_time).label("max_time"),
                )
                .filter(Postsale.order_detail_id.in_(detail_ids))
                .group_by(Postsale.order_detail_id)
                .subquery()
            )
            latest = (
                session.query(Postsale)
                .join(
                    subquery,
                    and_(
                        Postsale.order_detail_id == subquery.c.order_detail_id,
                        Postsale.create_time == subquery.c.max_time,
                    ),
                )
                .all()
            )
            for p in latest:
                postsale_summary.append(
                    {
                        "postsale_id": p.postsale_id,
                        "type": p.postsale_type.value if p.postsale_type else None,
                        "status": p.postsale_status,
                        "reason": p.postsale_reason,
                    }
                )

    return {
        "ok": True,
        "order_id": order.order_id,
        "order_status": order.order_status,
        "times": {
            "create": str(order.create_time) if order.create_time else None,
            "payment": str(order.payment_time) if order.payment_time else None,
            "delivered": str(order.delivered_time) if order.delivered_time else None,
            "complete": str(order.complete_time) if order.complete_time else None,
        },
        "line_items": lines,
        "amounts": {"total": total_amount, "discount": discount, "final": final},
        "receive": receive,
        "latest_logistics": logistics_tip,
        "postsale": postsale_summary,
    }


def list_receive_addresses(user_id: str) -> dict[str, Any]:
    with SessionLocal() as session:
        rows = session.query(ReceiveInfo).filter_by(user_id=user_id).all()
        addresses = [
            {
                "receive_id": r.receive_id,
                "name": r.receiver_name,
                "phone": r.receiver_phone,
                "province": r.receive_province,
                "city": r.receive_city,
                "district": r.receive_district,
                "street": r.receive_street_address,
            }
            for r in rows
        ]
    return {"ok": True, "addresses": addresses}


def list_provinces() -> dict[str, Any]:
    with SessionLocal() as session:
        provinces = sorted({r.province for r in session.query(Region).all()})
    return {"ok": True, "provinces": provinces}


def list_cities(province: str) -> dict[str, Any]:
    with SessionLocal() as session:
        cities = sorted(
            {r.city for r in session.query(Region).filter_by(province=province).all()}
        )
    return {"ok": True, "province": province, "cities": cities}


def list_districts(province: str, city: str) -> dict[str, Any]:
    with SessionLocal() as session:
        districts = sorted(
            {
                r.district
                for r in session.query(Region)
                .filter_by(province=province, city=city)
                .all()
            }
        )
    return {"ok": True, "province": province, "city": city, "districts": districts}


def preview_cancel(user_id: str, order_id: str) -> dict[str, Any]:
    with SessionLocal() as session:
        order = (
            session.query(OrderInfo)
            .join(OrderInfo.order_status_)
            .filter_by(order_id=order_id)
            .first()
        )
        if not order:
            return {"ok": False, "message": "未找到该订单"}
        if order.user_id != user_id:
            return {"ok": False, "message": "无权操作该订单"}
        if order.order_status_ and order.order_status_.status_code > 310:
            return {"ok": False, "message": "订单已发货，无法取消"}
        if order.order_status == "已取消":
            return {"ok": False, "message": "订单已是取消状态"}
        return {
            "ok": True,
            "need_confirm": True,
            "order_id": order_id,
            "order_status": order.order_status,
            "message": "请确认是否取消该订单",
        }


def cancel_order(user_id: str, order_id: str) -> dict[str, Any]:
    with SessionLocal() as session:
        order = (
            session.query(OrderInfo)
            .join(OrderInfo.order_status_)
            .filter_by(order_id=order_id)
            .first()
        )
        if not order:
            return {"ok": False, "message": "未找到该订单"}
        if order.user_id != user_id:
            return {"ok": False, "message": "无权操作该订单"}
        if order.order_status_ and order.order_status_.status_code > 310:
            return {"ok": False, "message": "订单已发货，无法取消"}
        if order.order_status == "已取消":
            return {"ok": False, "message": "订单已是取消状态"}

        old_status = order.order_status
        order.order_status = "已取消"
        order.complete_time = datetime.now()
        session.commit()

        msg = "订单已取消"
        if old_status == "待发货":
            msg += "，退款金额将在24小时内返还您的账户"
        return {
            "ok": True,
            "message": msg,
            "order_id": order_id,
            "previous_status": old_status,
        }


def update_receive_info(
    user_id: str,
    order_id: str,
    receive_id: Optional[str] = None,
    receiver_name: Optional[str] = None,
    receiver_phone: Optional[str] = None,
    receive_province: Optional[str] = None,
    receive_city: Optional[str] = None,
    receive_district: Optional[str] = None,
    receive_street_address: Optional[str] = None,
) -> dict[str, Any]:
    with SessionLocal() as session:
        order = session.query(OrderInfo).filter_by(order_id=order_id).first()
        if not order:
            return {"ok": False, "message": "未找到订单"}
        if order.user_id != user_id:
            return {"ok": False, "message": "无权操作该订单"}

        if receive_id:
            recv = session.query(ReceiveInfo).filter_by(receive_id=receive_id).first()
            if not recv:
                return {"ok": False, "message": "收货信息不存在"}
        else:
            required = [
                receiver_name,
                receiver_phone,
                receive_province,
                receive_city,
                receive_district,
                receive_street_address,
            ]
            if not all(required):
                return {
                    "ok": False,
                    "message": "新建地址需提供姓名、电话、省市区与详细地址",
                }
            existing = (
                session.query(ReceiveInfo)
                .filter_by(
                    user_id=user_id,
                    receiver_name=receiver_name,
                    receiver_phone=receiver_phone,
                    receive_province=receive_province,
                    receive_city=receive_city,
                    receive_district=receive_district,
                    receive_street_address=receive_street_address,
                )
                .first()
            )
            if existing:
                recv = existing
            else:
                recv = ReceiveInfo(
                    receive_id="rec" + uuid4().hex[:16],
                    user_id=user_id,
                    receiver_name=receiver_name,
                    receiver_phone=receiver_phone,
                    receive_province=receive_province,
                    receive_city=receive_city,
                    receive_district=receive_district,
                    receive_street_address=receive_street_address,
                )
                session.add(recv)
                session.flush()

        order.receive_id = recv.receive_id
        session.commit()
        return {
            "ok": True,
            "message": "订单收货信息已修改",
            "receive_id": recv.receive_id,
            "order_id": order_id,
        }
