"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/stores";
import { ROUTES, ROLES } from "@/lib/constants";

interface ProtectedRouteProps {
  children: React.ReactNode;
  allowedRoles?: string[];
}

export function ProtectedRoute({ children, allowedRoles }: ProtectedRouteProps) {
  const router = useRouter();
  const { isAuthenticated, isLoading, user, hasRole, getPrimaryRole } = useAuthStore();

  useEffect(() => {
    if (isLoading) return;

    if (!isAuthenticated) {
      router.replace(ROUTES.LOGIN);
      return;
    }

    if (allowedRoles && allowedRoles.length > 0) {
      const hasAllowedRole = allowedRoles.some((role) => hasRole(role));
      if (!hasAllowedRole) {
        // Redirect to user's primary dashboard
        const primaryRole = getPrimaryRole();
        const redirectPath = getRoleDashboard(primaryRole);
        router.replace(redirectPath);
      }
    }
  }, [isAuthenticated, isLoading, user, allowedRoles, hasRole, getPrimaryRole, router]);

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary-500 border-t-transparent" />
      </div>
    );
  }

  if (!isAuthenticated) {
    return null;
  }

  if (allowedRoles && allowedRoles.length > 0) {
    const hasAllowedRole = allowedRoles.some((role) => hasRole(role));
    if (!hasAllowedRole) {
      return null;
    }
  }

  return <>{children}</>;
}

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
