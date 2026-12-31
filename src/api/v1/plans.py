"""Plan, sign-in, and shared meal records for INIT-HF-001."""

from __future__ import annotations

import time
import uuid
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from jose import jwt
from pydantic import BaseModel, Field

from src.configs.jwt_settings import JWTSettings

router = APIRouter()

USERS: dict[str, dict[str, Any]] = {}
PLANS: dict[str, dict[str, Any]] = {}
MEALS: dict[str, dict[str, Any]] = {}
CATALOG: dict[str, dict[str, Any]] = {}


class SignupBody(BaseModel):
    email: str
    password: str
    role: str = "subscriber"


class LoginBody(BaseModel):
    email: str
    password: str


class PlanBody(BaseModel):
    name: str = "repeating healthy-meal plan"


class DietBody(BaseModel):
    diet: str = Field(min_length=1, max_length=200)


class SkipBody(BaseModel):
    week: str = Field(min_length=1, max_length=32)


def _token(user: dict[str, Any]) -> str:
    settings = JWTSettings.get_instance()
    now = int(time.time())
    payload = {
        "sub": user["id"],
        "role": user["role"],
        "email": user["email"],
        "iss": settings.issuer,
        "aud": settings.audience,
        "iat": now,
        "exp": now + settings.expiry_seconds,
    }
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


def current_user(request: Request) -> dict[str, Any]:
    auth = getattr(request.state, "auth", None)
    if auth is None:
        raise HTTPException(status_code=401, detail="sign-in required")
    user = next((u for u in USERS.values() if u["id"] == str(auth.user_id)), None)
    if user is None:
        raise HTTPException(status_code=401, detail="sign-in required")
    return user


@router.post("/auth/signup")
def signup(body: SignupBody) -> dict[str, Any]:
    email = body.email.strip().lower()
    if "@" not in email or not body.password:
        raise HTTPException(status_code=400, detail="email and password required")
    if email in USERS:
        raise HTTPException(status_code=409, detail="account exists")
    role = (
        body.role if body.role in {"subscriber", "kitchen", "delivery", "admin"} else "subscriber"
    )
    user = {"id": str(uuid.uuid4()), "email": email, "password": body.password, "role": role}
    USERS[email] = user
    return {"id": user["id"], "email": email, "role": role, "token": _token(user)}


@router.post("/auth/login")
def login(body: LoginBody) -> dict[str, Any]:
    email = body.email.strip().lower()
    user = USERS.get(email)
    if user is None or user["password"] != body.password:
        raise HTTPException(status_code=401, detail="sign-in failed")
    return {"id": user["id"], "email": email, "role": user["role"], "token": _token(user)}


@router.post("/plans")
def start_plan(body: PlanBody, request: Request) -> dict[str, Any]:
    user = current_user(request)
    plan = {
        "id": str(uuid.uuid4()),
        "user_id": user["id"],
        "name": body.name,
        "status": "active",
        "diet": None,
        "skipped_week": None,
        "payment": "unpaid",
    }
    PLANS[user["id"]] = plan
    return plan


@router.get("/plans/current")
def read_plan(request: Request) -> dict[str, Any]:
    user = current_user(request)
    plan = PLANS.get(user["id"])
    if plan is None:
        raise HTTPException(status_code=404, detail="no plan")
    return plan


@router.post("/plans/current/pause")
def pause_plan(request: Request) -> dict[str, Any]:
    user = current_user(request)
    plan = PLANS.get(user["id"])
    if plan is None:
        raise HTTPException(status_code=404, detail="no plan")
    plan["status"] = "paused"
    return plan


@router.post("/plans/current/resume")
def resume_plan(request: Request) -> dict[str, Any]:
    user = current_user(request)
    plan = PLANS.get(user["id"])
    if plan is None:
        raise HTTPException(status_code=404, detail="no plan")
    plan["status"] = "active"
    return plan


@router.post("/plans/current/diet")
def set_diet(body: DietBody, request: Request) -> dict[str, Any]:
    user = current_user(request)
    plan = PLANS.get(user["id"])
    if plan is None:
        raise HTTPException(status_code=404, detail="no plan")
    plan["diet"] = body.diet
    return plan


@router.post("/plans/current/skip")
def skip_week(body: SkipBody, request: Request) -> dict[str, Any]:
    user = current_user(request)
    plan = PLANS.get(user["id"])
    if plan is None:
        raise HTTPException(status_code=404, detail="no plan")
    plan["skipped_week"] = body.week
    return plan
