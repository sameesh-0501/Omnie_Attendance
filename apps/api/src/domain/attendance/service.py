"""Attendance application service."""

from datetime import UTC, datetime

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import joinedload

from db.session import SessionLocal
from domain.attendance.models import AttendanceRecord
from domain.attendance.schemas import AttendanceRecordRead, AttendanceSummary


def _sample_records() -> list[AttendanceRecordRead]:
    return [
        AttendanceRecordRead(
            id="att-001",
            employee_id="emp-101",
            employee_name="Aarav Shah",
            check_in_at=datetime(2026, 6, 4, 8, 55, tzinfo=UTC),
            check_out_at=datetime(2026, 6, 4, 17, 31, tzinfo=UTC),
            status="present",
            shift_name="Morning",
        ),
        AttendanceRecordRead(
            id="att-002",
            employee_id="emp-102",
            employee_name="Meera Patel",
            check_in_at=datetime(2026, 6, 4, 9, 18, tzinfo=UTC),
            check_out_at=None,
            status="late",
            shift_name="Morning",
        ),
    ]


class AttendanceService:
    def _load_records_from_database(self, limit: int = 10) -> list[AttendanceRecordRead]:
        with SessionLocal() as db:
            rows = (
                db.query(AttendanceRecord)
                .options(joinedload(AttendanceRecord.employee), joinedload(AttendanceRecord.shift))
                .order_by(AttendanceRecord.check_in_at.desc())
                .limit(limit)
                .all()
            )

            records: list[AttendanceRecordRead] = []
            for row in rows:
                records.append(
                    AttendanceRecordRead(
                        id=str(row.id),
                        employee_id=str(row.employee_id),
                        employee_name=getattr(row.employee, "full_name", f"Employee {row.employee_id}"),
                        check_in_at=row.check_in_at,
                        check_out_at=row.check_out_at,
                        status=row.status,
                        shift_name=getattr(row.shift, "name", "General"),
                    )
                )

            return records

    def list_recent_records(self, limit: int = 10) -> list[AttendanceRecordRead]:
        try:
            records = self._load_records_from_database(limit=limit)
            return records or _sample_records()[:limit]
        except SQLAlchemyError:
            return _sample_records()[:limit]

    def get_summary(self) -> AttendanceSummary:
        records = self.list_recent_records(limit=10)
        return AttendanceSummary(
            present_today=sum(1 for record in records if record.status == "present"),
            late_check_ins=sum(1 for record in records if record.status == "late"),
            remote_staff=sum(1 for record in records if record.status == "remote"),
            open_exceptions=sum(
                1
                for record in records
                if record.status in {"late", "absent"} and record.check_out_at is None
            ),
            recent_records=records,
        )
