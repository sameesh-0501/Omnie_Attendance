import type { Metadata } from "next";

import { LoginForm } from "@/components/common/LoginForm";

export const metadata: Metadata = {
  title: "Administrator Login"
};

export default function AdministratorLoginPage() {
  return <LoginForm title="Administrator Login" subtitle="Sign in to manage attendance." />;
}
