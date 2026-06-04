import { Box, Stack, Typography } from "@mui/material";

export interface PageHeaderProps {
  title: string;
  description?: string;
}

export function PageHeader({ title, description }: PageHeaderProps) {
  return (
    <Box>
      <Stack spacing={1}>
        <Typography variant="h3" component="h1" color="text.primary">
          {title}
        </Typography>
        {description ? (
          <Typography variant="body1" color="text.secondary">
            {description}
          </Typography>
        ) : null}
      </Stack>
    </Box>
  );
}
