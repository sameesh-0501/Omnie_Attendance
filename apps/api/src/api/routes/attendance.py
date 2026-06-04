from fastapi import APIRouter

from domain.attendance import AttendanceRecordRead, AttendanceService

router = APIRouter()


@router.get("/records", response_model=list[AttendanceRecordRead])
def get_records() -> list[AttendanceRecordRead]:
    return AttendanceService().list_recent_records()
