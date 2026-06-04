"use client";

import { AppBar, Box, Button, Toolbar, Typography } from "@mui/material";
import { signOut } from "next-auth/react";

export function AdminTopbar() {
  return (
    <AppBar position="sticky" color="default" elevation={0} sx={{ borderBottom: 1, borderColor: "divider" }}>
      <Toolbar sx={{ justifyContent: "space-between" }}>
        <Typography variant="h6" component="div">
          Attendance Dashboard
        </Typography>
        <Box>
          <Button variant="outlined" color="primary" onClick={() => void signOut({ callbackUrl: "/administrator/login" })}>
            Sign out
          </Button>
        </Box>
      </Toolbar>
    </AppBar>
  );
}
