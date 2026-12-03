"use client";

import { useAuthStore } from "@/stores";
import { Skeleton } from "@/components/ui";

interface AdminWelcomeHeaderProps {
  isLoading: boolean;
  tenantName?: string;
}

export function AdminWelcomeHeader({ isLoading, tenantName }: AdminWelcomeHeaderProps) {
  const { user } = useAuthStore();

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return "Good morning";
    if (hour < 17) return "Good afternoon";
    return "Good evening";
  };

  if (isLoading) {
    return (
      <div className="mb-8">
        <Skeleton className="h-8 w-64" />
        <Skeleton className="mt-2 h-5 w-96" />
      </div>
    );
  }

  return (
    <div className="mb-8">
      <h1 className="text-2xl font-bold text-secondary-900">
        {getGreeting()}, {user?.full_name || user?.username || "Administrator"}
      </h1>
      <p className="mt-1 text-secondary-600">
        Welcome to the admin dashboard.{" "}
        {tenantName && <span>Managing organization: <strong>{tenantName}</strong></span>}
      </p>
    </div>
  );
}
