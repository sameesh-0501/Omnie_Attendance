"use client";

import type { PropsWithChildren } from "react";

import { AppRouterCacheProvider } from "@mui/material-nextjs/v15-appRouter";
import { CssBaseline, ThemeProvider } from "@mui/material";
import { SessionProvider } from "next-auth/react";

import { theme } from "./theme";

export function ThemeRegistry({ children }: PropsWithChildren) {
  return (
    <AppRouterCacheProvider options={{ key: "mui" }}>
      <SessionProvider>
        <ThemeProvider theme={theme}>
          <CssBaseline />
          {children}
        </ThemeProvider>
      </SessionProvider>
    </AppRouterCacheProvider>
  );
}
