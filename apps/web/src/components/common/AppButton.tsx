import type { ButtonProps } from "@mui/material";
import Button from "@mui/material/Button";

export interface AppButtonProps extends ButtonProps {}

export function AppButton(props: AppButtonProps) {
  return <Button {...props} />;
}
