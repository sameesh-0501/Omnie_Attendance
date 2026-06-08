from fastapi import APIRouter

from .departments import router as departments_router
from .designations import router as designations_router
from .employee_manager_mapping import router as employee_manager_mapping_router
from .employees import router as employees_router
from .permissions import router as permissions_router
from .role_permissions import router as role_permissions_router
from .roles import router as roles_router
from .attendance import router as attendance_router
from .attendance_regularizations import router as attendance_regularizations_router
from .auth import router as auth_router
from .dashboard import router as dashboard_router
from .health import router as health_router
from .user_roles import router as user_roles_router
from .shifts import router as shifts_router  
from .holidays import router as holidays_router
from .leave import router as leave_router

router = APIRouter()
router.include_router(health_router, tags=["Health"])
router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
router.include_router(attendance_router, prefix="/attendance", tags=["Attendance"])
router.include_router(
    attendance_regularizations_router,
    prefix="/attendance/regularizations",
    tags=["Attendance Regularizations"],
)
router.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])
router.include_router(departments_router)
router.include_router(designations_router)
router.include_router(employees_router)
router.include_router(employee_manager_mapping_router)
router.include_router(permissions_router)
router.include_router(roles_router)
router.include_router(role_permissions_router)
router.include_router(user_roles_router)
router.include_router(shifts_router, prefix="/shifts")  
router.include_router(holidays_router, prefix="/holidays")
router.include_router(leave_router, prefix="/leaves")
