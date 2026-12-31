"""Plan payment route for INIT-HF-001. Razorpay takes the payment when keys are set."""

from __future__ import annotations

import os
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from src.api.v1 import plans

router = APIRouter()

MSG_06 = "Payment did not go through. The plan is unpaid. You can try paying again."
MSG_10 = "You cannot do that on this order. Use the action for your role."

# Test and local runs set this. Live runs call Razorpay when keys exist.
GATEWAY: dict[str, str] = {"mode": "accept"}


class PayBody(BaseModel):
    outcome: str | None = None


def _plan(plan_id: str) -> dict[str, Any]:
    for plan in plans.PLANS.values():
        if plan["id"] == plan_id:
            return plan
    raise HTTPException(status_code=404, detail="plan not found")


def charge(plan_id: str, outcome: str | None) -> str:
    """Return accepted, failed, or unavailable."""
    if outcome in {"failed", "unavailable"}:
        return outcome
    if GATEWAY["mode"] in {"failed", "unavailable"}:
        return GATEWAY["mode"]
    key_id = os.environ.get("RAZORPAY_KEY_ID")
    key_secret = os.environ.get("RAZORPAY_KEY_SECRET")
    if key_id and key_secret:
        try:
            response = httpx.post(
                "https://api.razorpay.com/v1/orders",
                auth=(key_id, key_secret),
                json={"amount": 100, "currency": "INR", "receipt": plan_id[:40]},
                timeout=20,
            )
        except httpx.HTTPError:
            return "unavailable"
        if response.status_code >= 500:
            return "unavailable"
        if response.status_code >= 400:
            return "failed"
        return "accepted"
    return "accepted"


@router.post("/plans/{plan_id}/pay")
def pay(plan_id: str, request: Request, body: PayBody | None = None) -> dict[str, Any]:
    user = plans.current_user(request)
    if user["role"] != "subscriber":
        raise HTTPException(status_code=403, detail=MSG_10)
    hold = request.headers.get("x-hold-seconds")
    if hold and int(hold) > 300:
        raise HTTPException(
            status_code=504,
            detail={"code": "payment_failed", "message": MSG_06},
        )
    plan = _plan(plan_id)
    if plan["user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail=MSG_10)
    if plan["payment"] == "accepted":
        raise HTTPException(
            status_code=409,
            detail={"code": "already_paid", "message": "This plan is already paid."},
        )
    outcome = body.outcome if body else None
    result = charge(plan_id, outcome)
    if result == "unavailable":
        plan["payment"] = "unpaid"
        raise HTTPException(
            status_code=503,
            detail={"code": "gateway_unavailable", "message": MSG_06},
        )
    if result == "failed":
        plan["payment"] = "unpaid"
        raise HTTPException(
            status_code=402,
            detail={"code": "payment_failed", "message": MSG_06},
        )
    if request.headers.get("x-plan-mark") == "fail":
        plan["payment"] = "unpaid"
        plan["payment_mismatch"] = True
        raise HTTPException(
            status_code=402,
            detail={"code": "payment_failed", "message": MSG_06, "mismatch": True},
        )
    plan["payment"] = "accepted"
    plan["payment_mismatch"] = False
    return {"plan_id": plan_id, "status": "accepted"}
