"use client";

import { Card, CardHeader, CardTitle, CardContent, Skeleton } from "@/components/ui";
import {
  UserGroupIcon,
  ClipboardDocumentCheckIcon,
  DocumentTextIcon,
  ExclamationTriangleIcon,
} from "@heroicons/react/24/outline";
import type { MentorDashboardStats } from "@/types/mentor";

interface MentoringOverviewProps {
  stats: MentorDashboardStats | null;
  isLoading: boolean;
  error?: string | null;
}

const statCards = [
  {
    key: "total_trainees",
    label: "Assigned Trainees",
    icon: UserGroupIcon,
    color: "text-blue-600",
    bgColor: "bg-blue-100",
  },
  {
    key: "active_trainees",
    label: "Active Trainees",
    icon: UserGroupIcon,
    color: "text-green-600",
    bgColor: "bg-green-100",
  },
  {
    key: "pending_evaluations",
    label: "Pending Evaluations",
    icon: ClipboardDocumentCheckIcon,
    color: "text-amber-600",
    bgColor: "bg-amber-100",
  },
  {
    key: "assignments_to_review",
    label: "Assignments to Review",
    icon: DocumentTextIcon,
    color: "text-purple-600",
    bgColor: "bg-purple-100",
  },
];

export function MentoringOverview({ stats, isLoading, error }: MentoringOverviewProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Mentoring Overview</CardTitle>
      </CardHeader>
      <CardContent>
        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700 text-sm">
            {error}
          </div>
        )}

        {isLoading && (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="rounded-lg border border-secondary-200 p-4">
                <Skeleton className="h-10 w-10 rounded-full" />
                <Skeleton className="mt-3 h-6 w-16" />
                <Skeleton className="mt-1 h-4 w-24" />
              </div>
            ))}
          </div>
        )}

        {!isLoading && !error && (
          <>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              {statCards.map((card) => {
                const value = stats?.[card.key as keyof MentorDashboardStats] ?? 0;
                return (
                  <div
                    key={card.key}
                    className="rounded-lg border border-secondary-200 p-4 transition-shadow hover:shadow-md"
                  >
                    <div className={`inline-flex rounded-full p-2 ${card.bgColor}`}>
                      <card.icon className={`h-6 w-6 ${card.color}`} />
                    </div>
                    <p className="mt-3 text-2xl font-semibold text-secondary-900">{value}</p>
                    <p className="text-sm text-secondary-500">{card.label}</p>
                  </div>
                );
              })}
            </div>

            {stats?.total_trainees === 0 && (
              <div className="mt-4 flex items-center gap-2 rounded-lg border border-amber-200 bg-amber-50 p-4 text-amber-700">
                <ExclamationTriangleIcon className="h-5 w-5" />
                <p className="text-sm">
                  No trainees are currently assigned to you. Contact an administrator to get trainees assigned.
                </p>
              </div>
            )}
          </>
        )}
      </CardContent>
    </Card>
  );
}
