"use client";

import { Card, CardHeader, CardTitle, CardContent, SkeletonList } from "@/components/ui";
import { ClockIcon, CheckCircleIcon, AcademicCapIcon, ChatBubbleLeftIcon, DocumentTextIcon } from "@heroicons/react/24/outline";
import type { RecentActivity as RecentActivityType } from "@/types/learning";

interface RecentActivityProps {
  activities: RecentActivityType[];
  isLoading: boolean;
  error?: string | null;
}

const activityIcons = {
  course_completed: AcademicCapIcon,
  quiz_passed: CheckCircleIcon,
  assignment_submitted: DocumentTextIcon,
  chat_started: ChatBubbleLeftIcon,
  lesson_completed: CheckCircleIcon,
};

const activityColors = {
  course_completed: "text-emerald-600 bg-emerald-100",
  quiz_passed: "text-amber-600 bg-amber-100",
  assignment_submitted: "text-blue-600 bg-blue-100",
  chat_started: "text-purple-600 bg-purple-100",
  lesson_completed: "text-green-600 bg-green-100",
};

function formatTimestamp(timestamp: string): string {
  const date = new Date(timestamp);
  const now = new Date();
  const diffMinutes = Math.floor((now.getTime() - date.getTime()) / (1000 * 60));

  if (diffMinutes < 1) return "Just now";
  if (diffMinutes < 60) return `${diffMinutes}m ago`;
  const diffHours = Math.floor(diffMinutes / 60);
  if (diffHours < 24) return `${diffHours}h ago`;
  const diffDays = Math.floor(diffHours / 24);
  if (diffDays < 7) return `${diffDays}d ago`;
  return date.toLocaleDateString();
}

export function RecentActivity({ activities, isLoading, error }: RecentActivityProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <ClockIcon className="h-5 w-5" />
          Recent Activity
        </CardTitle>
      </CardHeader>
      <CardContent>
        {isLoading && <SkeletonList count={4} />}

        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700 text-sm">
            {error}
          </div>
        )}

        {!isLoading && !error && activities.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-3 mb-3">
              <ClockIcon className="h-6 w-6 text-secondary-400" />
            </div>
            <p className="text-secondary-600">No recent activity</p>
            <p className="text-sm text-secondary-500 mt-1">
              Start learning to see your activity here
            </p>
          </div>
        )}

        {!isLoading && !error && activities.length > 0 && (
          <div className="space-y-4">
            {activities.slice(0, 5).map((activity) => {
              const Icon = activityIcons[activity.type] || ClockIcon;
              const colorClass = activityColors[activity.type] || "text-secondary-600 bg-secondary-100";
              const [iconColor, bgColor] = colorClass.split(" ");

              return (
                <div key={activity.id} className="flex items-start gap-3">
                  <div className={`rounded-full p-2 ${bgColor}`}>
                    <Icon className={`h-4 w-4 ${iconColor}`} />
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-medium text-secondary-900">{activity.title}</p>
                    <p className="text-sm text-secondary-500">{activity.description}</p>
                    <p className="text-xs text-secondary-400 mt-1">
                      {formatTimestamp(activity.timestamp)}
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
