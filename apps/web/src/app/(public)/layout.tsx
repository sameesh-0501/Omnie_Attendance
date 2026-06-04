import type { ReactNode } from "react";

import { Box } from "@mui/material";

import { Footer, Navbar } from "@/components/layout";

export default function PublicLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <Box sx={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <Navbar />
      <Box component="main" sx={{ flex: 1 }}>
        {children}
      </Box>
      <Footer />
    </Box>
  );
}
