import type { AttendanceRecord, AuthUser, Shift } from "@/types";

export const mockAdminUser: AuthUser = {
  id: "admin-1",
  name: "Attendance Admin",
  email: "admin@omnieattendance.local",
  role: "admin"
};

export const mockShifts: Shift[] = [
  {
    id: "shift-1",
    name: "Morning",
    startTime: "09:00",
    endTime: "17:00"
  }
];

export const mockAttendanceRecords: AttendanceRecord[] = [
  {
    id: "att-001",
    employeeId: "emp-101",
    employeeName: "Aarav Shah",
    checkInAt: "2026-06-04T08:55:00.000Z",
    checkOutAt: "2026-06-04T17:31:00.000Z",
    status: "present",
    shiftName: "Morning"
  },
  {
    id: "att-002",
    employeeId: "emp-102",
    employeeName: "Meera Patel",
    checkInAt: "2026-06-04T09:18:00.000Z",
    checkOutAt: null,
    status: "late",
    shiftName: "Morning"
  }
];
