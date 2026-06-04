import Link from "next/link";

import { Box, Divider, List, ListItemButton, ListItemText, Stack, Typography } from "@mui/material";

import { adminNavItems } from "@/content";

export function AdminSidebar() {
  return (
    <Box
      sx={{
        width: 280,
        flexShrink: 0,
        borderRight: 1,
        borderColor: "divider",
        bgcolor: "background.paper",
        height: "100%"
      }}
    >
      <Stack spacing={2} sx={{ p: 3 }}>
        <Typography variant="h6" sx={{ fontFamily: "var(--font-playfair-display)" }}>
          Omnie Attendance
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Admin workspace
        </Typography>
      </Stack>
      <Divider />
      <List>
        {adminNavItems.map((item) => (
          <ListItemButton key={item.href} component={Link} href={item.href}>
            <ListItemText primary={item.label} />
          </ListItemButton>
        ))}
      </List>
    </Box>
  );
}
