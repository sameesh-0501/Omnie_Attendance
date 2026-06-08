from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.dependencies import check_role
from core.dependencies import get_db
from core.dependencies import get_request_user
from domain.auth import CurrentUser
from domain.attendance.schemas import AttendanceSummary
from services.dashboard import DashboardService

router = APIRouter()


@router.get("/summary", response_model=AttendanceSummary)
def get_summary(
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_request_user()),
    _authorized=Depends(check_role()),
) -> AttendanceSummary:
    return DashboardService().get_summary(db, current_user)
