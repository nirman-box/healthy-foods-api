"""Admin orders, counts, meals, users, and settings for INIT-HF-001."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from src.api.v1 import meals, plans

router = APIRouter()

MSG_09 = "There are no orders yet. Check again after a subscriber books."
MSG_10 = "You cannot do that on this order. Use the action for your role."
MSG_12 = "That did not finish. Try again."
MSG_15 = "This meal is removed. Confirm transfer of the meal plan to a new meal plan."
MSG_16 = "There are no meals yet. Create a meal before a subscriber books."

TRANSFERS: dict[str, dict[str, Any]] = {}


class MealBody(BaseModel):
    name: str = Field(min_length=1)
    slot: str = Field(min_length=1)
    kcal: int | None = Field(default=None, ge=1, le=2000)
    price: int | None = Field(default=None, ge=1, le=5000)
    tag: str | None = Field(default=None, max_length=20)
    image: str | None = Field(default=None, max_length=80)


class UserBody(BaseModel):
    email: str
    password: str
    role: str


class TimelineBody(BaseModel):
    hours: int = Field(ge=1, le=168)


class TransferBody(BaseModel):
    from_meal: str
    to_meal: str


def _admin(request: Request) -> dict[str, Any]:
    user = plans.current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail=MSG_10)
    return user


def _guard(request: Request) -> None:
    if request.headers.get("x-fail-save") == "1":
        raise HTTPException(status_code=503, detail=MSG_12)
    hold = request.headers.get("x-hold-seconds")
    if hold and int(hold) > 60:
        raise HTTPException(status_code=504, detail=MSG_12)


def _counts() -> dict[str, Any]:
    booked = cancelled = delivered = 0
    pending = False
    for meal in plans.MEALS.values():
        if meal.get("counts_pending"):
            pending = True
            continue
        if meal["status"] == "cancelled":
            cancelled += 1
        elif meal["status"] == "delivered":
            delivered += 1
        elif meal["status"] in {"booked", "ready"}:
            booked += 1
    missing = []
    if pending:
        missing = ["cancelled"]
    return {
        "booked": booked,
        "cancelled": None if pending else cancelled,
        "delivered": delivered,
        "missing": missing,
        "records": len(plans.MEALS),
    }


@router.get("/admin/orders")
def orders(request: Request) -> dict[str, Any]:
    _admin(request)
    _guard(request)
    rows = [
        {
            "meal_id": meal["meal_id"],
            "status": meal["status"],
            "name": meal["name"],
            "slot": meal["slot"],
        }
        for meal in plans.MEALS.values()
    ]
    return {"orders": rows, "message": None if rows else MSG_09}


@router.get("/admin/counts")
def counts(request: Request) -> dict[str, Any]:
    _admin(request)
    return _counts()


@router.get("/admin/meals")
def list_catalog(request: Request) -> dict[str, Any]:
    _admin(request)
    rows = [item for item in plans.CATALOG.values() if not item.get("removed")]
    from src.api.v1.meals import unique_catalog

    rows = unique_catalog(rows)
    return {"meals": rows, "message": None if rows else MSG_16}


@router.post("/admin/meals")
def create_meal(body: MealBody, request: Request) -> dict[str, Any]:
    _admin(request)
    _guard(request)
    wanted = (body.name.strip().lower(), body.slot)
    for existing in plans.CATALOG.values():
        if existing.get("removed"):
            continue
        if (str(existing.get("name", "")).strip().lower(), str(existing.get("slot", ""))) == wanted:
            raise HTTPException(
                status_code=409, detail="This meal is already on the menu for that slot."
            )
    item = {
        "catalog_id": str(uuid.uuid4()),
        "name": body.name,
        "slot": body.slot,
        "kcal": body.kcal,
        "price": body.price,
        "tag": body.tag,
        "image": body.image,
        "removed": False,
    }
    plans.CATALOG[item["catalog_id"]] = item
    return item


@router.post("/admin/meals/{catalog_id}/remove")
def remove_meal(catalog_id: str, request: Request) -> dict[str, Any]:
    _admin(request)
    _guard(request)
    item = plans.CATALOG.get(catalog_id)
    if item is None or item.get("removed"):
        raise HTTPException(status_code=404, detail="meal not found")
    item["removed"] = True
    return {"catalog_id": catalog_id, "removed": True, "message": MSG_15}


@router.post("/admin/transfers")
def confirm_transfer(body: TransferBody, request: Request) -> dict[str, Any]:
    _admin(request)
    _guard(request)
    source = plans.CATALOG.get(body.from_meal)
    target = plans.CATALOG.get(body.to_meal)
    if source is None or not source.get("removed") or target is None or target.get("removed"):
        raise HTTPException(status_code=409, detail=MSG_12)
    transfer_id = str(uuid.uuid4())
    TRANSFERS[transfer_id] = {
        "transfer_id": transfer_id,
        "from_meal": body.from_meal,
        "to_meal": body.to_meal,
        "confirmed": True,
    }
    return TRANSFERS[transfer_id]


@router.post("/admin/users")
def add_user(body: UserBody, request: Request) -> dict[str, Any]:
    _admin(request)
    email = body.email.strip().lower()
    if body.role not in {"kitchen", "delivery", "subscriber", "admin"}:
        raise HTTPException(status_code=400, detail=MSG_12)
    if email in plans.USERS:
        raise HTTPException(status_code=409, detail="account exists")
    user = {"id": str(uuid.uuid4()), "email": email, "password": body.password, "role": body.role}
    plans.USERS[email] = user
    return {"id": user["id"], "email": email, "role": body.role}


@router.post("/admin/cancel-timeline")
def set_timeline(body: TimelineBody, request: Request) -> dict[str, Any]:
    _admin(request)
    meals.SETTINGS["cancel_hours"] = body.hours
    return {"cancel_hours": body.hours}


@router.get("/admin/payments")
def payments(request: Request) -> dict[str, Any]:
    _admin(request)
    rows = []
    for plan in plans.PLANS.values():
        owner = next((user for user in plans.USERS.values() if user["id"] == plan["user_id"]), None)
        rows.append(
            {
                "plan_id": plan["id"],
                "payment": plan.get("payment", "unpaid"),
                "user_id": plan["user_id"],
                "email": None if owner is None else owner["email"],
                "mismatch": plan.get("payment_mismatch", False),
            }
        )
    return {"payments": rows}


@router.get("/admin/metrics")
def metrics(request: Request, status: str | None = None) -> dict[str, Any]:
    _admin(request)
    rows = list(plans.MEALS.values())
    if status:
        rows = [meal for meal in rows if meal["status"] == status]
    return {"status": status, "count": len(rows), "records_kept": len(plans.MEALS)}
