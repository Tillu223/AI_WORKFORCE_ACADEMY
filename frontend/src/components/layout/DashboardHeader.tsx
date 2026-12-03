"use client";

import Link from "next/link";
import { useAuthStore } from "@/stores";
import { Avatar, Button } from "@/components/ui";
import { APP_NAME, ROUTES } from "@/lib/constants";
import { ArrowRightOnRectangleIcon, BellIcon } from "@heroicons/react/24/outline";

export function DashboardHeader() {
  const { user, logout, getPrimaryRole } = useAuthStore();
  const primaryRole = getPrimaryRole();

  const handleLogout = async () => {
    await logout();
  };

  const getDashboardRoute = () => {
    switch (primaryRole) {
      case "admin":
        return ROUTES.ADMIN.DASHBOARD;
      case "mentor":
      case "instructor":
        return ROUTES.MENTOR.DASHBOARD;
      default:
        return ROUTES.TRAINEE.DASHBOARD;
    }
  };

  return (
    <header className="fixed left-0 right-0 top-0 z-50 flex h-16 items-center justify-between border-b border-secondary-200 bg-white px-4">
      <Link href={getDashboardRoute()} className="flex items-center gap-2">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-600 text-white font-bold">
          AI
        </div>
        <span className="text-lg font-semibold text-secondary-900">{APP_NAME}</span>
      </Link>

      <div className="flex items-center gap-4">
        <button
          className="relative rounded-lg p-2 text-secondary-500 hover:bg-secondary-100"
          aria-label="Notifications"
        >
          <BellIcon className="h-5 w-5" />
          <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-red-500" />
        </button>

        <div className="flex items-center gap-3">
          <Avatar fallback={user?.full_name || "User"} size="sm" />
          <div className="hidden md:block">
            <p className="text-sm font-medium text-secondary-900">{user?.full_name}</p>
            <p className="text-xs capitalize text-secondary-500">{primaryRole}</p>
          </div>
        </div>

        <Button variant="ghost" size="sm" onClick={handleLogout} className="text-secondary-600" data-testid="logout-button">
          <ArrowRightOnRectangleIcon className="h-5 w-5" />
          <span className="ml-2 hidden md:inline">Logout</span>
        </Button>
      </div>
    </header>
  );
}
