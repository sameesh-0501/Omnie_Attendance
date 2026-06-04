import type { ReactNode } from "react";

import { redirect } from "next/navigation";
import { Box, Stack } from "@mui/material";
import { getServerSession } from "next-auth";

import { AdminSidebar, AdminTopbar } from "@/components/admin";
import { authOptions } from "@/lib";

export default async function SecureLayout({ children }: Readonly<{ children: ReactNode }>) {
  const session = await getServerSession(authOptions);

  if (!session?.user) {
    redirect("/administrator/login");
  }

  return (
    <Stack direction="row" sx={{ minHeight: "100vh" }}>
      <AdminSidebar />
      <Box sx={{ flex: 1, display: "flex", flexDirection: "column" }}>
        <AdminTopbar />
        <Box component="main" sx={{ flex: 1, p: 4 }}>
          {children}
        </Box>
      </Box>
    </Stack>
  );
}
