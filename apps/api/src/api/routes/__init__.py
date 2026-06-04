from fastapi import APIRouter

from .attendance import router as attendance_router
from .auth import router as auth_router
from .dashboard import router as dashboard_router
from .health import router as health_router

router = APIRouter()
router.include_router(health_router, tags=["health"])
router.include_router(auth_router, prefix="/auth", tags=["auth"])
router.include_router(attendance_router, prefix="/attendance", tags=["attendance"])
router.include_router(dashboard_router, prefix="/dashboard", tags=["dashboard"])
