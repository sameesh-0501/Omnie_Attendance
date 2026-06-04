import Link from "next/link";

import Grid2 from "@mui/material/Grid2";
import { Box, Button, Container, Paper, Stack, Typography } from "@mui/material";

export function HeroSection() {
  return (
    <Box sx={{ py: { xs: 8, md: 12 } }}>
      <Container>
        <Grid2 container spacing={4} alignItems="center">
          <Grid2 size={{ xs: 12, md: 7 }}>
            <Stack spacing={3}>
              <Typography variant="overline" color="secondary.main" letterSpacing={3}>
                ATTENDANCE OPERATIONS
              </Typography>
              <Typography variant="h1" component="h1" sx={{ maxWidth: 720 }}>
                Omnie Attendance
              </Typography>
              <Stack direction="row" spacing={2}>
                <Button component={Link} href="/administrator/login" variant="contained">
                  Open Admin
                </Button>
                <Button component={Link} href="/login" variant="outlined">
                  Sign In
                </Button>
              </Stack>
            </Stack>
          </Grid2>
          <Grid2 size={{ xs: 12, md: 5 }}>
            <Paper elevation={0} sx={{ p: 4, border: 1, borderColor: "divider" }}>
              <Typography variant="h6" gutterBottom>
                Today&apos;s snapshot
              </Typography>
              <Stack spacing={2}>
                <Typography variant="body2" color="text.secondary">
                  124 people present, 8 late arrivals, 4 open exceptions.
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Designed for quick admin oversight and shift visibility.
                </Typography>
              </Stack>
            </Paper>
          </Grid2>
        </Grid2>
      </Container>
    </Box>
  );
}
