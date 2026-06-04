import type { ReactNode } from "react";

import { Box } from "@mui/material";

export default function AdministratorLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      {children}
    </Box>
  );
}
