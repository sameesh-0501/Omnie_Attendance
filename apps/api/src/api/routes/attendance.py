from fastapi import APIRouter, Depends

from core.dependencies import check_role
from domain.attendance.schemas import AttendanceRecordRead
from domain.attendance.service import AttendanceService

router = APIRouter()


@router.get("/records", response_model=list[AttendanceRecordRead])
def get_records(current_user=Depends(check_role())) -> list[AttendanceRecordRead]:
    return AttendanceService().list_recent_records()
