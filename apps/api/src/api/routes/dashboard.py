from fastapi import APIRouter, Depends

from core.dependencies import check_role
from domain.attendance.schemas import AttendanceSummary
from services.dashboard import DashboardService

router = APIRouter()


@router.get("/summary", response_model=AttendanceSummary)
def get_summary(current_user=Depends(check_role())) -> AttendanceSummary:
    return DashboardService().get_summary()
