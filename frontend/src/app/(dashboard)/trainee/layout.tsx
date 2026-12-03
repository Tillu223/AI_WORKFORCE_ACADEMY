"use client";

import { ReactNode } from "react";
import { TraineeSidebar, DashboardHeader } from "@/components/layout";
import { ProtectedRoute } from "@/components/auth";
import { ROLES } from "@/lib/constants";

export default function TraineeDashboardLayout({ children }: { children: ReactNode }) {
  return (
    <ProtectedRoute allowedRoles={[ROLES.TRAINEE, ROLES.MENTOR, ROLES.ADMIN]}>
      <div className="min-h-screen bg-secondary-50">
        <DashboardHeader />
        <TraineeSidebar />
        <main className="ml-64 pt-16">
          <div className="p-6">
            {children}
          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}
