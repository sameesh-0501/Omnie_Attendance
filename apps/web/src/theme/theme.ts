import { createTheme } from "@mui/material/styles";

const fontHeading = "var(--font-playfair-display), Georgia, serif";
const fontBody = "var(--font-dm-sans), system-ui, sans-serif";

export const theme = createTheme({
  palette: {
    primary: {
      main: "#17324d"
    },
    secondary: {
      main: "#c97c5d"
    },
    background: {
      default: "#f7f5f1",
      paper: "#ffffff"
    },
    text: {
      primary: "#14213d",
      secondary: "#5f6b7a"
    }
  },
  typography: {
    fontFamily: fontBody,
    h1: {
      fontFamily: fontHeading,
      fontWeight: 700
    },
    h2: {
      fontFamily: fontHeading,
      fontWeight: 700
    },
    h3: {
      fontFamily: fontHeading,
      fontWeight: 700
    },
    h4: {
      fontFamily: fontHeading,
      fontWeight: 700
    },
    h5: {
      fontFamily: fontHeading,
      fontWeight: 700
    },
    h6: {
      fontFamily: fontHeading,
      fontWeight: 700
    }
  },
  shape: {
    borderRadius: 16
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          textTransform: "none",
          fontWeight: 700
        }
      }
    }
  }
});
