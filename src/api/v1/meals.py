"""Meal booking, kitchen, and delivery routes for INIT-HF-001."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from src.api.v1 import plans

router = APIRouter()

SETTINGS: dict[str, Any] = {"cancel_hours": 24}
DROP_OFFS: dict[str, dict[str, Any]] = {}

MSG_05 = "This meal can no longer be cancelled. You can pause or skip a later meal on the plan."
MSG_07 = "There is no booked meal to mark. Check again when a subscriber books."
MSG_08 = "There is no ready meal to deliver. Check again when kitchen marks a meal ready."
MSG_10 = "You cannot do that on this order. Use the action for your role."
MSG_12 = "That did not finish. Try again."


class BookBody(BaseModel):
    catalog_id: str
    slot: str


class DropOffBody(BaseModel):
    address: str = Field(min_length=1)
    pin: str = Field(min_length=1)


class CatalogBody(BaseModel):
    name: str
    slot: str


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _parse(slot: str) -> datetime:
    value = datetime.fromisoformat(slot.replace("Z", "+00:00"))
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value


def _user(request: Request) -> dict[str, Any]:
    return plans.current_user(request)


def _require(user: dict[str, Any], role: str) -> None:
    if user["role"] != role:
        raise HTTPException(status_code=403, detail=MSG_10)


def _fail_or_hold(request: Request) -> None:
    if request.headers.get("x-fail-save") == "1":
        raise HTTPException(status_code=503, detail=MSG_12)
    hold = request.headers.get("x-hold-seconds")
    if hold and int(hold) > 60:
        raise HTTPException(status_code=504, detail=MSG_12)


def _meal(meal_id: str) -> dict[str, Any]:
    meal = plans.MEALS.get(meal_id)
    if meal is None:
        raise HTTPException(status_code=404, detail="meal not found")
    return meal


def _public(meal: dict[str, Any]) -> dict[str, Any]:
    slot = _parse(meal["slot"])
    missed = meal["status"] == "ready" and slot < _now()
    return {
        "meal_id": meal["meal_id"],
        "catalog_id": meal["catalog_id"],
        "name": meal["name"],
        "slot": meal["slot"],
        "status": meal["status"],
        "subscriber_id": meal["subscriber_id"],
        "missed": missed or meal.get("handover_unrecorded", False),
        "counts_pending": meal.get("counts_pending", False),
        "delivery_visible": meal["status"] == "ready" and not meal.get("delivery_held", False),
    }


def _catalog_key(item: dict[str, Any]) -> tuple[str, str]:
    return (str(item.get("name", "")).strip().lower(), str(item.get("slot", "")))


def unique_catalog(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[tuple[str, str]] = set()
    unique: list[dict[str, Any]] = []
    for item in rows:
        key = _catalog_key(item)
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique


@router.get("/catalog")
def list_catalog(request: Request) -> dict[str, Any]:
    _user(request)
    rows = [item for item in plans.CATALOG.values() if not item.get("removed")]
    return {"meals": unique_catalog(rows)}


@router.post("/catalog")
def seed_catalog(body: CatalogBody, request: Request) -> dict[str, Any]:
    """Admin-created meals are owned by the admin task; booking needs a catalog row."""
    user = _user(request)
    _require(user, "admin")
    wanted = (body.name.strip().lower(), body.slot)
    for existing in plans.CATALOG.values():
        if existing.get("removed"):
            continue
        if (str(existing.get("name", "")).strip().lower(), str(existing.get("slot", ""))) == wanted:
            raise HTTPException(
                status_code=409, detail="This meal is already on the menu for that slot."
            )
    item = {"catalog_id": str(uuid.uuid4()), "name": body.name, "slot": body.slot, "removed": False}
    plans.CATALOG[item["catalog_id"]] = item
    return item


@router.post("/meals")
def book(body: BookBody, request: Request) -> dict[str, Any]:
    user = _user(request)
    _require(user, "subscriber")
    _fail_or_hold(request)
    item = plans.CATALOG.get(body.catalog_id)
    if item is None or item.get("removed"):
        raise HTTPException(status_code=404, detail="meal not found")
    for existing in plans.MEALS.values():
        if (
            existing["subscriber_id"] == user["id"]
            and existing["name"] == item["name"]
            and existing["slot"] == body.slot
            and existing["status"] != "cancelled"
        ):
            return {
                "meal_id": existing["meal_id"],
                "status": existing["status"],
                "name": existing["name"],
                "slot": existing["slot"],
            }
    meal_id = str(uuid.uuid4())
    meal = {
        "meal_id": meal_id,
        "catalog_id": item["catalog_id"],
        "name": item["name"],
        "slot": body.slot,
        "status": "booked",
        "subscriber_id": user["id"],
        "counts_pending": False,
        "delivery_held": False,
        "handover_unrecorded": False,
    }
    plans.MEALS[meal_id] = meal
    return {"meal_id": meal_id, "status": "booked", "name": meal["name"], "slot": meal["slot"]}


@router.get("/meals")
def list_meals(request: Request) -> dict[str, Any]:
    user = _user(request)
    rows = [_public(meal) for meal in plans.MEALS.values()]
    if user["role"] == "subscriber":
        rows = [row for row in rows if row["subscriber_id"] == user["id"]]
    elif user["role"] == "kitchen":
        rows = [row for row in rows if row["status"] in {"booked", "ready"}]
    elif user["role"] == "delivery":
        rows = [row for row in rows if row["delivery_visible"] or row["status"] == "delivered"]
    message = None
    if user["role"] == "kitchen" and not rows:
        message = MSG_07
    if user["role"] == "delivery" and not rows:
        message = MSG_08
    return {"meals": rows, "message": message}


@router.post("/meals/{meal_id}/ready")
def ready(meal_id: str, request: Request) -> dict[str, Any]:
    user = _user(request)
    _require(user, "kitchen")
    _fail_or_hold(request)
    meal = _meal(meal_id)
    if meal["status"] != "booked":
        raise HTTPException(status_code=409, detail=MSG_07)
    meal["status"] = "ready"
    if request.headers.get("x-hold-delivery-list") == "1":
        meal["delivery_held"] = True
    return {"meal_id": meal_id, "status": "ready"}


@router.post("/meals/{meal_id}/kitchen-cancel")
def kitchen_cancel(meal_id: str, request: Request) -> dict[str, Any]:
    user = _user(request)
    _require(user, "kitchen")
    _fail_or_hold(request)
    meal = _meal(meal_id)
    if meal["status"] != "booked":
        raise HTTPException(status_code=409, detail=MSG_07)
    meal["status"] = "cancelled"
    return {"meal_id": meal_id, "status": "cancelled"}


@router.post("/meals/{meal_id}/deliver")
def deliver(meal_id: str, request: Request) -> dict[str, Any]:
    user = _user(request)
    _require(user, "delivery")
    _fail_or_hold(request)
    meal = _meal(meal_id)
    if meal["status"] != "ready" or meal.get("delivery_held"):
        raise HTTPException(status_code=409, detail=MSG_08)
    if request.headers.get("x-record-delivered") == "0":
        meal["handover_unrecorded"] = True
        return {"meal_id": meal_id, "status": "ready", "missed": True}
    meal["status"] = "delivered"
    meal["handover_unrecorded"] = False
    return {"meal_id": meal_id, "status": "delivered"}


@router.post("/meals/{meal_id}/cancel")
def cancel(meal_id: str, request: Request) -> dict[str, Any]:
    user = _user(request)
    _require(user, "subscriber")
    _fail_or_hold(request)
    meal = _meal(meal_id)
    if meal["subscriber_id"] != user["id"]:
        raise HTTPException(status_code=403, detail=MSG_10)
    deadline = _parse(meal["slot"]) - timedelta(hours=int(SETTINGS["cancel_hours"]))
    if _now() > deadline:
        raise HTTPException(status_code=409, detail=MSG_05)
    if meal["status"] not in {"booked", "ready"}:
        raise HTTPException(status_code=409, detail=MSG_05)
    meal["status"] = "cancelled"
    if request.headers.get("x-hold-count") == "1":
        meal["counts_pending"] = True
    return {"meal_id": meal_id, "status": "cancelled", "counts_pending": meal["counts_pending"]}


@router.post("/drop-off")
def set_drop_off(body: DropOffBody, request: Request) -> dict[str, Any]:
    user = _user(request)
    _require(user, "subscriber")
    DROP_OFFS[user["id"]] = {"address": body.address, "pin": body.pin, "subscriber_id": user["id"]}
    return DROP_OFFS[user["id"]]


@router.get("/drop-off/{subscriber_id}")
def read_drop_off(subscriber_id: str, request: Request) -> dict[str, Any]:
    user = _user(request)
    if user["role"] not in {"subscriber", "delivery"}:
        raise HTTPException(status_code=403, detail=MSG_10)
    if user["role"] == "subscriber" and user["id"] != subscriber_id:
        raise HTTPException(status_code=403, detail=MSG_10)
    drop = DROP_OFFS.get(subscriber_id)
    if drop is None:
        raise HTTPException(status_code=404, detail="no drop-off")
    return drop
