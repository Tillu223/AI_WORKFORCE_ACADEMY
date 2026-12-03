"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/stores";
import { ROUTES, ROLES } from "@/lib/constants";

function getRoleDashboard(role: string | null): string {
  switch (role) {
    case ROLES.ADMIN:
      return ROUTES.ADMIN.DASHBOARD;
    case ROLES.MENTOR:
    case ROLES.INSTRUCTOR:
      return ROUTES.MENTOR.DASHBOARD;
    case ROLES.TRAINEE:
    default:
      return ROUTES.TRAINEE.DASHBOARD;
  }
}

export default function HomePage() {
  const router = useRouter();
  const { isAuthenticated, isLoading, getPrimaryRole } = useAuthStore();

  useEffect(() => {
    if (isLoading) return;

    if (isAuthenticated) {
      const primaryRole = getPrimaryRole();
      router.replace(getRoleDashboard(primaryRole));
    } else {
      router.replace(ROUTES.LOGIN);
    }
  }, [isAuthenticated, isLoading, getPrimaryRole, router]);

  return (
    <div className="flex h-screen items-center justify-center">
      <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary-600 border-t-transparent" />
    </div>
  );
}
