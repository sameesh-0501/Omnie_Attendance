import type { Metadata } from "next";

import { LoginForm } from "@/components/common/LoginForm";

export const metadata: Metadata = {
  title: "Login"
};

export default function PublicLoginPage() {
  return <LoginForm title="Admin Login" subtitle="Access the attendance dashboard." />;
}
