"use client";

import { Card, CardHeader, CardTitle, CardContent, Skeleton } from "@/components/ui";
import {
  ClockIcon,
  DocumentTextIcon,
  ChatBubbleLeftIcon,
  CheckCircleIcon,
  UserPlusIcon,
} from "@heroicons/react/24/outline";
import type { MentorActivity } from "@/types/mentor";

interface RecentMentoringActivityProps {
  activities: MentorActivity[];
  isLoading: boolean;
  error?: string | null;
}

const activityIcons: Record<string, React.ElementType> = {
  feedback_given: ChatBubbleLeftIcon,
  assignment_graded: DocumentTextIcon,
  trainee_assigned: UserPlusIcon,
  support_resolved: CheckCircleIcon,
};

const activityColors: Record<string, string> = {
  feedback_given: "bg-blue-100 text-blue-600",
  assignment_graded: "bg-purple-100 text-purple-600",
  trainee_assigned: "bg-green-100 text-green-600",
  support_resolved: "bg-emerald-100 text-emerald-600",
};

function formatTimeAgo(dateString: string): string {
  const date = new Date(dateString);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  const diffHours = Math.floor(diffMs / 3600000);
  const diffDays = Math.floor(diffMs / 86400000);

  if (diffMins < 60) return `${diffMins}m ago`;
  if (diffHours < 24) return `${diffHours}h ago`;
  if (diffDays < 7) return `${diffDays}d ago`;
  return date.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

export function RecentMentoringActivity({ activities, isLoading, error }: RecentMentoringActivityProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <ClockIcon className="h-5 w-5" />
          Recent Activity
        </CardTitle>
      </CardHeader>
      <CardContent>
        {isLoading && (
          <div className="space-y-4">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="flex gap-3">
                <Skeleton className="h-8 w-8 rounded-full" />
                <div className="flex-1">
                  <Skeleton className="h-4 w-48" />
                  <Skeleton className="mt-1 h-3 w-20" />
                </div>
              </div>
            ))}
          </div>
        )}

        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700 text-sm">
            {error}
          </div>
        )}

        {!isLoading && !error && activities.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-3 mb-3">
              <ClockIcon className="h-8 w-8 text-secondary-400" />
            </div>
            <h3 className="font-medium text-secondary-900">No Recent Activity</h3>
            <p className="mt-1 text-sm text-secondary-500 max-w-xs">
              Your mentoring activities will appear here as you interact with your trainees.
            </p>
            <p className="mt-3 text-xs text-secondary-400">
              Note: Activity tracking API is pending implementation.
            </p>
          </div>
        )}

        {!isLoading && !error && activities.length > 0 && (
          <div className="space-y-4">
            {activities.slice(0, 8).map((activity) => {
              const Icon = activityIcons[activity.type] || ClockIcon;
              const colorClass = activityColors[activity.type] || "bg-secondary-100 text-secondary-600";
              return (
                <div key={activity.id} className="flex gap-3">
                  <div className={`flex h-8 w-8 items-center justify-center rounded-full ${colorClass}`}>
                    <Icon className="h-4 w-4" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm text-secondary-900">{activity.description}</p>
                    <p className="text-xs text-secondary-400">
                      {formatTimeAgo(activity.timestamp)}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
