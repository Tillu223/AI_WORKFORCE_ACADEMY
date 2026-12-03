"use client";

import { Card, CardContent, Skeleton } from "@/components/ui";
import {
  UsersIcon,
  AcademicCapIcon,
  BookOpenIcon,
  DocumentTextIcon,
  ClipboardDocumentCheckIcon,
  UserGroupIcon,
} from "@heroicons/react/24/outline";
import type { AdminDashboardStats } from "@/types/admin";

interface PlatformOverviewProps {
  stats: AdminDashboardStats;
  isLoading: boolean;
}

export function PlatformOverview({ stats, isLoading }: PlatformOverviewProps) {
  const statCards = [
    {
      label: "Total Users",
      value: stats.total_users,
      icon: UsersIcon,
      color: "text-blue-600 bg-blue-100",
    },
    {
      label: "Active Trainees",
      value: stats.active_trainees,
      icon: AcademicCapIcon,
      color: "text-green-600 bg-green-100",
    },
    {
      label: "Mentors",
      value: stats.total_mentors,
      icon: UserGroupIcon,
      color: "text-purple-600 bg-purple-100",
    },
    {
      label: "Learning Paths",
      value: stats.total_learning_paths,
      icon: BookOpenIcon,
      color: "text-indigo-600 bg-indigo-100",
    },
    {
      label: "Courses",
      value: stats.total_courses,
      icon: AcademicCapIcon,
      color: "text-teal-600 bg-teal-100",
    },
    {
      label: "Documents",
      value: stats.total_documents,
      icon: DocumentTextIcon,
      color: "text-orange-600 bg-orange-100",
    },
    {
      label: "Pending Assignments",
      value: stats.pending_assignments,
      icon: ClipboardDocumentCheckIcon,
      color: "text-yellow-600 bg-yellow-100",
    },
    {
      label: "Avg Completion Rate",
      value: `${stats.average_completion_rate}%`,
      icon: AcademicCapIcon,
      color: "text-emerald-600 bg-emerald-100",
    },
  ];

  if (isLoading) {
    return (
      <div className="mb-8">
        <h2 className="mb-4 text-lg font-semibold text-secondary-900">Platform Overview</h2>
        <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
          {[1, 2, 3, 4, 5, 6, 7, 8].map((i) => (
            <Card key={i}>
              <CardContent className="p-4">
                <Skeleton className="h-10 w-10 rounded-full" />
                <Skeleton className="mt-3 h-6 w-16" />
                <Skeleton className="mt-1 h-4 w-24" />
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  const hasNoData = stats.total_users === 0 && stats.total_learning_paths === 0;

  return (
    <div className="mb-8">
      <h2 className="mb-4 text-lg font-semibold text-secondary-900">Platform Overview</h2>
      {hasNoData && (
        <div className="mb-4 rounded-lg border border-yellow-200 bg-yellow-50 p-3 text-sm text-yellow-700">
          No platform data available. Some statistics require backend APIs that are pending implementation.
        </div>
      )}
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        {statCards.map((stat) => (
          <Card key={stat.label}>
            <CardContent className="p-4">
              <div className={`inline-flex rounded-full p-2 ${stat.color}`}>
                <stat.icon className="h-6 w-6" />
              </div>
              <p className="mt-3 text-2xl font-bold text-secondary-900">{stat.value}</p>
              <p className="text-sm text-secondary-600">{stat.label}</p>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
