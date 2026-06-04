import type { Metadata } from "next";

import { redirect } from "next/navigation";

export const metadata: Metadata = {
  title: "Secure Area"
};

export default function SecureIndexPage() {
  redirect("/administrator/secure/dashboard");
}
