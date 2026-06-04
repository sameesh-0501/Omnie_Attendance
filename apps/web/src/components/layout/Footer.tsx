import { Box, Container, Typography } from "@mui/material";

export function Footer() {
  return (
    <Box component="footer" sx={{ py: 4 }}>
      <Container>
        <Typography variant="body2" color="text.secondary">
          © {new Date().getFullYear()} Omnie Attendance. Built for attendance operations.
        </Typography>
      </Container>
    </Box>
  );
}
