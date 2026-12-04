"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { LandingPage } from "@/components/landing/LandingPage";
import { LoadingState } from "@/components/ui/Loading";
import { useAuth } from "@/lib/auth-context";

export default function RootPage() {
  const { user, ready } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!ready || !user) return;
    if (!user.onboarding_complete) router.replace("/onboarding");
    else router.replace("/home");
  }, [ready, user, router]);

  if (!ready) {
    return <LoadingState label="Loading UNITIANS…" />;
  }

  if (!user) {
    return <LandingPage />;
  }

  return <LoadingState label="Opening your feed…" />;
}
