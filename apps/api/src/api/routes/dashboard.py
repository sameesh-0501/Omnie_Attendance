from fastapi import APIRouter

from domain.attendance import AttendanceSummary
from services.dashboard import DashboardService

router = APIRouter()


@router.get("/summary", response_model=AttendanceSummary)
def get_summary() -> AttendanceSummary:
    return DashboardService().get_summary()
