import Link from "next/link";

import { AppBar, Button, Stack, Toolbar, Typography } from "@mui/material";

import { publicNavItems } from "@/content";

export function Navbar() {
  return (
    <AppBar position="sticky" color="transparent" elevation={0}>
      <Toolbar sx={{ justifyContent: "space-between", backdropFilter: "blur(16px)" }}>
        <Typography variant="h6" component={Link} href="/" sx={{ fontFamily: "var(--font-playfair-display)" }}>
          Omnie Attendance
        </Typography>
        <Stack direction="row" spacing={1}>
          {publicNavItems.map((item) => (
            <Button key={item.href} component={Link} href={item.href} variant="text" color="inherit">
              {item.label}
            </Button>
          ))}
        </Stack>
      </Toolbar>
    </AppBar>
  );
}
