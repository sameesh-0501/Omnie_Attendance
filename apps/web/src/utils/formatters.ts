import type { AttendanceStatus } from "@/types";

export function formatDateTime(value: string | Date): string {
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short"
  }).format(typeof value === "string" ? new Date(value) : value);
}

export function formatAttendanceStatus(status: AttendanceStatus): string {
  return status.replaceAll("_", " ");
}
