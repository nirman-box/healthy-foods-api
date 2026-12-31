"""API v1 — compose product routers here."""

from fastapi import APIRouter

api_router = APIRouter()

from src.api.v1.plans import router as plans_router

api_router.include_router(plans_router)
