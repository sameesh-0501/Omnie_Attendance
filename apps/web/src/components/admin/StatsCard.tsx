import { Paper, Stack, Typography } from "@mui/material";

export interface StatsCardProps {
  label: string;
  value: string;
  delta: string;
}

export function StatsCard({ label, value, delta }: StatsCardProps) {
  return (
    <Paper elevation={0} sx={{ p: 3, border: 1, borderColor: "divider", minHeight: 160 }}>
      <Stack spacing={1}>
        <Typography variant="body2" color="text.secondary">
          {label}
        </Typography>
        <Typography variant="h4" component="div">
          {value}
        </Typography>
        <Typography variant="body2" color="secondary.main">
          {delta}
        </Typography>
      </Stack>
    </Paper>
  );
}
