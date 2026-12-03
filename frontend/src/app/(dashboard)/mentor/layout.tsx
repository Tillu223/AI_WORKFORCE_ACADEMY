"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/stores";
import { ROUTES, ROLES } from "@/lib/constants";
import { DashboardHeader } from "@/components/layout/DashboardHeader";
import { MentorSidebar } from "@/components/layout/MentorSidebar";

export default function MentorLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const router = useRouter();
  const { isAuthenticated, hasRole } = useAuthStore();

  useEffect(() => {
    if (!isAuthenticated) {
      router.replace(ROUTES.LOGIN);
      return;
    }

    if (!hasRole(ROLES.MENTOR) && !hasRole(ROLES.ADMIN)) {
      router.replace(ROUTES.HOME);
    }
  }, [isAuthenticated, hasRole, router]);

  if (!isAuthenticated || (!hasRole(ROLES.MENTOR) && !hasRole(ROLES.ADMIN))) {
    return null;
  }

  return (
    <div className="min-h-screen bg-secondary-50">
      <DashboardHeader />
      <MentorSidebar />
      <main className="ml-64 pt-16">{children}</main>
    </div>
  );
}
