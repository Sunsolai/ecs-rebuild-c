"""Domain write activities — MySQL side effects for Temporal workers."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Optional
from uuid import uuid4

from temporalio import activity

from packages.shared.commands import (
    CancelOrderCommand,
    CreatePostsaleCommand,
    ModifyAddressCommand,
)
from packages.shared.db.models import OrderDetail, OrderInfo, Postsale, ReceiveInfo
from packages.shared.db.session import SessionLocal
from sqlalchemy.orm import joinedload


@activity.defn(name="cancel_order_activity")
def cancel_order_activity(payload: dict[str, Any]) -> dict[str, Any]:
    cmd = CancelOrderCommand.model_validate(payload)
    with SessionLocal() as session:
        order = (
            session.query(OrderInfo)
            .join(OrderInfo.order_status_)
            .filter_by(order_id=cmd.order_id)
            .first()
        )
        if not order:
            return {"ok": False, "message": "未找到该订单"}
        if order.user_id != cmd.user_id:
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
            "order_id": cmd.order_id,
            "previous_status": old_status,
        }


@activity.defn(name="modify_address_activity")
def modify_address_activity(payload: dict[str, Any]) -> dict[str, Any]:
    cmd = ModifyAddressCommand.model_validate(payload)
    with SessionLocal() as session:
        order = session.query(OrderInfo).filter_by(order_id=cmd.order_id).first()
        if not order:
            return {"ok": False, "message": "未找到订单"}
        if order.user_id != cmd.user_id:
            return {"ok": False, "message": "无权操作该订单"}

        if cmd.receive_id:
            recv = (
                session.query(ReceiveInfo).filter_by(receive_id=cmd.receive_id).first()
            )
            if not recv:
                return {"ok": False, "message": "收货信息不存在"}
        else:
            required = [
                cmd.receiver_name,
                cmd.receiver_phone,
                cmd.receive_province,
                cmd.receive_city,
                cmd.receive_district,
                cmd.receive_street_address,
            ]
            if not all(required):
                return {
                    "ok": False,
                    "message": "新建地址需提供姓名、电话、省市区与详细地址",
                }
            existing = (
                session.query(ReceiveInfo)
                .filter_by(
                    user_id=cmd.user_id,
                    receiver_name=cmd.receiver_name,
                    receiver_phone=cmd.receiver_phone,
                    receive_province=cmd.receive_province,
                    receive_city=cmd.receive_city,
                    receive_district=cmd.receive_district,
                    receive_street_address=cmd.receive_street_address,
                )
                .first()
            )
            if existing:
                recv = existing
            else:
                recv = ReceiveInfo(
                    receive_id="rec" + uuid4().hex[:16],
                    user_id=cmd.user_id,
                    receiver_name=cmd.receiver_name,
                    receiver_phone=cmd.receiver_phone,
                    receive_province=cmd.receive_province,
                    receive_city=cmd.receive_city,
                    receive_district=cmd.receive_district,
                    receive_street_address=cmd.receive_street_address,
                )
                session.add(recv)
                session.flush()

        order.receive_id = recv.receive_id
        session.commit()
        return {
            "ok": True,
            "message": "订单收货信息已修改",
            "receive_id": recv.receive_id,
            "order_id": cmd.order_id,
        }


@activity.defn(name="create_postsale_activity")
def create_postsale_activity(payload: dict[str, Any]) -> dict[str, Any]:
    cmd = CreatePostsaleCommand.model_validate(payload)
    with SessionLocal() as session:
        detail = (
            session.query(OrderDetail)
            .options(joinedload(OrderDetail.order))
            .filter_by(order_detail_id=cmd.order_detail_id)
            .first()
        )
        if not detail:
            return {"ok": False, "message": "订单明细不存在"}
        if detail.order.user_id != cmd.user_id:
            return {"ok": False, "message": "无权操作该订单明细"}

        postsale = Postsale(
            postsale_id="pts" + uuid4().hex[:16],
            create_time=datetime.now(),
            order_detail_id=cmd.order_detail_id,
            postsale_reason=cmd.postsale_reason,
            postsale_status="审核中",
            receive_id=detail.order.receive_id,
            complete_time=None,
            refund_amount=(
                None if cmd.postsale_type == "换货" else detail.final_amount
            ),
            postsale_type=cmd.postsale_type,
        )

        auto_msg: Optional[str] = None
        delivered = detail.order.delivered_time
        if (
            cmd.postsale_reason == "不喜欢/不想要了"
            and delivered
            and datetime.now() - delivered < timedelta(days=7)
            and float(detail.total_amount) < 100
            and cmd.postsale_type in ("退货", "换货")
        ):
            postsale.postsale_status = (
                "退货中" if cmd.postsale_type == "退货" else "换退货"
            )
            auto_msg = f"满足7天退换货条件，系统将自动为您安排{cmd.postsale_type}"

        session.add(postsale)
        session.commit()
        postsale_id = postsale.postsale_id
        status = postsale.postsale_status

    if auto_msg:
        return {
            "ok": True,
            "postsale_id": postsale_id,
            "status": status,
            "message": auto_msg,
        }
    return {
        "ok": True,
        "postsale_id": postsale_id,
        "status": status,
        "message": f"您的{cmd.postsale_type}申请已提交，审核结果将在48小时内通知您",
    }
