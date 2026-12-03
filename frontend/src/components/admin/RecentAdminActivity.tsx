"use client";

import { Card, CardHeader, CardTitle, CardContent, Skeleton } from "@/components/ui";
import {
  ClockIcon,
  UserPlusIcon,
  PencilSquareIcon,
  TrashIcon,
  DocumentPlusIcon,
  CogIcon,
} from "@heroicons/react/24/outline";
import type { AdminActivity, AdminActivityType } from "@/types/admin";

interface RecentAdminActivityProps {
  activities: AdminActivity[];
  isLoading: boolean;
}

export function RecentAdminActivity({
  activities,
  isLoading,
}: RecentAdminActivityProps) {
  const getActivityIcon = (type: AdminActivityType) => {
    switch (type) {
      case "user_created":
        return <UserPlusIcon className="h-5 w-5 text-green-600" />;
      case "user_updated":
        return <PencilSquareIcon className="h-5 w-5 text-blue-600" />;
      case "user_deactivated":
        return <TrashIcon className="h-5 w-5 text-red-600" />;
      case "tenant_created":
      case "tenant_updated":
        return <CogIcon className="h-5 w-5 text-purple-600" />;
      case "course_created":
      case "course_updated":
      case "learning_path_created":
      case "learning_path_updated":
        return <DocumentPlusIcon className="h-5 w-5 text-indigo-600" />;
      case "document_uploaded":
      case "document_processed":
        return <DocumentPlusIcon className="h-5 w-5 text-orange-600" />;
      case "settings_updated":
        return <CogIcon className="h-5 w-5 text-secondary-600" />;
      default:
        return <ClockIcon className="h-5 w-5 text-secondary-400" />;
    }
  };

  const getActivityColor = (type: AdminActivityType) => {
    switch (type) {
      case "user_created":
        return "bg-green-100";
      case "user_updated":
        return "bg-blue-100";
      case "user_deactivated":
        return "bg-red-100";
      case "tenant_created":
      case "tenant_updated":
        return "bg-purple-100";
      case "course_created":
      case "course_updated":
      case "learning_path_created":
      case "learning_path_updated":
        return "bg-indigo-100";
      case "document_uploaded":
      case "document_processed":
        return "bg-orange-100";
      default:
        return "bg-secondary-100";
    }
  };

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMins / 60);
    const diffDays = Math.floor(diffHours / 24);

    if (diffMins < 1) return "Just now";
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;

    return date.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
    });
  };

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <ClockIcon className="h-5 w-5" />
            Recent Administrative Activity
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {[1, 2, 3, 4, 5].map((i) => (
              <div key={i} className="flex items-start gap-3">
                <Skeleton className="h-10 w-10 rounded-full" />
                <div className="flex-1">
                  <Skeleton className="h-4 w-full" />
                  <Skeleton className="mt-1 h-3 w-24" />
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <ClockIcon className="h-5 w-5" />
          Recent Administrative Activity
        </CardTitle>
      </CardHeader>
      <CardContent>
        {activities.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-4">
              <ClockIcon className="h-8 w-8 text-secondary-400" />
            </div>
            <p className="mt-3 font-medium text-secondary-900">No Recent Activity</p>
            <p className="mt-1 text-sm text-secondary-500">
              Activity log API is pending implementation.
            </p>
            <p className="mt-2 text-xs text-secondary-400">
              Administrative actions will appear here once the API is available.
            </p>
          </div>
        )}

        {activities.length > 0 && (
          <div className="space-y-4">
            {activities.map((activity) => (
              <div key={activity.id} className="flex items-start gap-3">
                <div className={`rounded-full p-2 ${getActivityColor(activity.type)}`}>
                  {getActivityIcon(activity.type)}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-secondary-900">{activity.description}</p>
                  <div className="mt-1 flex items-center gap-2 text-xs text-secondary-500">
                    <span>by {activity.performed_by}</span>
                    <span>•</span>
                    <span>{formatTimestamp(activity.timestamp)}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
