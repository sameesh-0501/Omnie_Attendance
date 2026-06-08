from __future__ import annotations

import unittest
from datetime import UTC, date, datetime, time
from zoneinfo import ZoneInfo

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from db.base import Base
from domain.attendance.models import AttendanceRecord
from domain.attendance.schemas import AttendanceCheckInRequest, AttendanceCheckOutRequest
from domain.attendance_regularizations.schemas import (
    AttendanceRegularizationCreate,
    AttendanceRegularizationReview,
)
from domain.auth import CurrentUser
from domain.department.model import Department
from domain.employee.model import Employee
from domain.employee_manager_mapping.model import EmployeeManagerMapping
from domain.holidays.models import Holiday, HolidayEmployeeException
from domain.permissions.model import Permission
from domain.role_permissions.model import RolePermission
from domain.roles.model import Role
from domain.user_roles.model import UserRole
from domain.designation.model import Designation
from domain.shifts.models import EmployeeShift, Shift
from domain.attendance_regularizations.models import AttendanceRegularization
from services.attendance_regularization_service import make_regularization_service
from services.attendance_service import AttendanceServiceError, make_attendance_service


ORG_TZ = ZoneInfo("Asia/Kolkata")


def _build_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    return SessionLocal(), engine


def _seed_basic_employee_graph(db):
    manager = Employee(
        employee_code="M001",
        full_name="Manager One",
        email="manager@example.com",
        password_hash="pbkdf2_sha256$120000$00112233445566778899aabbccddeeff$00112233445566778899aabbccddeeff",
        status="active",
    )
    employee = Employee(
        employee_code="E001",
        full_name="Employee One",
        email="employee@example.com",
        password_hash="pbkdf2_sha256$120000$00112233445566778899aabbccddeeff$00112233445566778899aabbccddeeff",
        manager=manager,
        status="active",
    )
    department = Department(name="Engineering", manager=manager)
    db.add_all([manager, employee, department])
    db.flush()

    shift = Shift(
        name="Day Shift",
        start_time=time(9, 0),
        end_time=time(17, 0),
        is_night_shift=False,
        grace_minutes=15,
        half_day_hours=4.5,
        short_leave_hours=2.0,
        is_active=True,
        created_by=manager.id,
        created_at=date.today(),
    )
    db.add(shift)
    db.flush()

    assignment = EmployeeShift(
        employee_id=employee.id,
        shift_id=shift.id,
        effective_from=date.today(),
        effective_to=None,
        assigned_by=manager.id,
        reason="default shift",
        created_at=date.today(),
    )
    db.add(assignment)
    db.commit()
    return manager, employee, shift


class AttendanceServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db, self.engine = _build_session()
        self.manager, self.employee, self.shift = _seed_basic_employee_graph(self.db)

    def tearDown(self) -> None:
        self.db.close()
        self.engine.dispose()

    def _employee_service(self):
        return make_attendance_service(
            self.db,
            CurrentUser(
                id=str(self.employee.id),
                name=self.employee.full_name,
                email=self.employee.email,
                roles=["employee"],
            ),
        )

    def test_check_in_and_duplicate_rejected(self) -> None:
        service = self._employee_service()
        check_in_at = datetime.combine(date.today(), time(9, 30), tzinfo=ORG_TZ)

        result = service.check_in(
            AttendanceCheckInRequest(
                check_in_at=check_in_at,
                work_mode="office",
                check_in_source="web",
            )
        )

        self.assertEqual(result.employee_id, self.employee.id)
        self.assertEqual(result.status, "late")
        self.assertEqual(result.late_minutes, 15)

        with self.assertRaises(AttendanceServiceError) as exc_info:
            service.check_in(
                AttendanceCheckInRequest(
                    check_in_at=check_in_at,
                    work_mode="office",
                    check_in_source="web",
                )
            )

        self.assertEqual(exc_info.exception.status_code, 409)
        self.assertEqual(exc_info.exception.error_code, "duplicate_check_in")

    def test_checkout_without_open_record_rejected(self) -> None:
        service = self._employee_service()

        with self.assertRaises(AttendanceServiceError) as exc_info:
            service.check_out(
                AttendanceCheckOutRequest(
                    check_out_at=datetime.combine(date.today(), time(17, 0), tzinfo=ORG_TZ),
                    check_out_source="web",
                )
            )

        self.assertEqual(exc_info.exception.status_code, 409)
        self.assertEqual(exc_info.exception.error_code, "open_record_missing")

    def test_regularization_approval_creates_attendance_record(self) -> None:
        admin_user = CurrentUser(
            id="admin-1",
            name="Admin",
            email="admin@example.com",
            roles=["admin"],
        )
        regularization_service = make_regularization_service(self.db, admin_user)

        payload = AttendanceRegularizationCreate(
            attendance_date=date.today(),
            requested_check_in_at=datetime.combine(date.today(), time(9, 30), tzinfo=ORG_TZ),
            requested_check_out_at=datetime.combine(date.today(), time(17, 0), tzinfo=ORG_TZ),
            reason="Forgot to punch out",
        )
        created = regularization_service.create_regularization(payload, employee_id=self.employee.id)
        approved = regularization_service.review_regularization(
            created.id,
            AttendanceRegularizationReview(approve=True, review_comment="Approved"),
        )

        self.assertEqual(approved.status, "approved")

        record = (
            self.db.query(AttendanceRecord)
            .filter(AttendanceRecord.employee_id == self.employee.id)
            .one()
        )
        self.assertEqual(record.total_work_minutes, 450)
        self.assertEqual(record.status, "late")
        self.assertIsNotNone(record.check_out_at)


if __name__ == "__main__":
    unittest.main()
