import type { Metadata } from "next";

import { HeroSection } from "@/components/public";

export const metadata: Metadata = {
  title: "Home"
};

export default function PublicHomePage() {
  return <HeroSection />;
}
