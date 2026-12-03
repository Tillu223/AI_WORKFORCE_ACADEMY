"use client";

import { Card, CardContent, SkeletonStats } from "@/components/ui";
import {
  BookOpenIcon,
  AcademicCapIcon,
  TrophyIcon,
  ClockIcon,
} from "@heroicons/react/24/outline";
import type { TraineeDashboardStats } from "@/types/learning";

interface StatsOverviewProps {
  stats: TraineeDashboardStats | null;
  isLoading: boolean;
  error?: string | null;
}

const statConfig = [
  {
    key: "total_enrolled_paths" as const,
    name: "Enrolled Paths",
    icon: BookOpenIcon,
    color: "bg-blue-500",
    iconColor: "text-blue-600",
    bgColor: "bg-blue-100",
  },
  {
    key: "completed_courses" as const,
    name: "Courses Completed",
    icon: AcademicCapIcon,
    color: "bg-emerald-500",
    iconColor: "text-emerald-600",
    bgColor: "bg-emerald-100",
  },
  {
    key: "average_quiz_score" as const,
    name: "Avg Quiz Score",
    icon: TrophyIcon,
    color: "bg-amber-500",
    iconColor: "text-amber-600",
    bgColor: "bg-amber-100",
    suffix: "%",
  },
  {
    key: "upcoming_deadlines" as const,
    name: "Upcoming Deadlines",
    icon: ClockIcon,
    color: "bg-red-500",
    iconColor: "text-red-600",
    bgColor: "bg-red-100",
  },
];

export function StatsOverview({ stats, isLoading, error }: StatsOverviewProps) {
  if (isLoading) {
    return <SkeletonStats count={4} />;
  }

  if (error) {
    return (
      <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
        Failed to load statistics: {error}
      </div>
    );
  }

  if (!stats) {
    return null;
  }

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {statConfig.map((stat) => (
        <Card key={stat.key}>
          <CardContent className="flex items-center gap-4 p-6">
            <div className={`flex h-12 w-12 items-center justify-center rounded-lg ${stat.bgColor}`}>
              <stat.icon className={`h-6 w-6 ${stat.iconColor}`} />
            </div>
            <div>
              <p className="text-sm text-secondary-600">{stat.name}</p>
              <p className="text-2xl font-bold text-secondary-900">
                {stats[stat.key]}
                {stat.suffix || ""}
              </p>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
