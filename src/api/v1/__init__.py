"""API v1 — compose product routers here."""

from fastapi import APIRouter

api_router = APIRouter()

from src.api.v1.plans import router as plans_router
from src.api.v1.meals import router as meals_router
from src.api.v1.payments import router as payments_router
from src.api.v1.admin import router as admin_router

api_router.include_router(plans_router)
api_router.include_router(meals_router)
api_router.include_router(payments_router)
api_router.include_router(admin_router)
