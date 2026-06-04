export type AttendanceStatus = "present" | "late" | "absent" | "remote";

export interface AttendanceRecord {
  id: string;
  employeeId: string;
  employeeName: string;
  checkInAt: string;
  checkOutAt?: string | null;
  status: AttendanceStatus;
  shiftName: string;
}

export interface Shift {
  id: string;
  name: string;
  startTime: string;
  endTime: string;
}
