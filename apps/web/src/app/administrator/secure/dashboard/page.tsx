import type { Metadata } from "next";

import Grid2 from "@mui/material/Grid2";
import { Box, Stack, Typography } from "@mui/material";
import { getServerSession } from "next-auth";

import { DataTable, PageHeader } from "@/components/common";
import { StatsCard } from "@/components/admin";
import { dashboardMetrics } from "@/content";
import { authOptions } from "@/lib";
import { mockAttendanceRecords } from "@/mocks";
import { formatDateTime, formatAttendanceStatus } from "@/utils";

export const metadata: Metadata = {
  title: "Dashboard"
};

export default async function DashboardPage() {
  const session = await getServerSession(authOptions);

  return (
    <Stack spacing={4}>
      <PageHeader
        title="Dashboard Home"
        description={`Welcome back${session?.user?.name ? `, ${session.user.name}` : ""}. Monitor attendance at a glance.`}
      />

      <Grid2 container spacing={3}>
        {dashboardMetrics.map((metric) => (
          <Grid2 key={metric.label} size={{ xs: 12, sm: 6, lg: 3 }}>
            <StatsCard {...metric} />
          </Grid2>
        ))}
      </Grid2>

      <Box>
        <Typography variant="h5" gutterBottom>
          Recent attendance
        </Typography>
        <DataTable
          rows={mockAttendanceRecords}
          columns={[
            { key: "employeeName", label: "Employee" },
            { key: "shiftName", label: "Shift" },
            {
              key: "checkInAt",
              label: "Check-in",
              render: (row) => formatDateTime(row.checkInAt)
            },
            {
              key: "status",
              label: "Status",
              render: (row) => formatAttendanceStatus(row.status)
            }
          ]}
        />
      </Box>
    </Stack>
  );
}
