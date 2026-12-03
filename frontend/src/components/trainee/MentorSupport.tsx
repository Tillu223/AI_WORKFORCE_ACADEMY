"use client";

import { Card, CardHeader, CardTitle, CardContent, Avatar, Button, Skeleton } from "@/components/ui";
import { UserGroupIcon, EnvelopeIcon, CalendarIcon, VideoCameraIcon } from "@heroicons/react/24/outline";
import type { MentorInfo } from "@/types/learning";

interface MentorSupportProps {
  mentor: MentorInfo | null;
  isLoading: boolean;
  error?: string | null;
}

export function MentorSupport({ mentor, isLoading, error }: MentorSupportProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <UserGroupIcon className="h-5 w-5" />
          Mentor Support
        </CardTitle>
      </CardHeader>
      <CardContent>
        {isLoading && (
          <div className="flex items-center gap-4">
            <Skeleton className="h-12 w-12 rounded-full" />
            <div className="space-y-2">
              <Skeleton className="h-4 w-32" />
              <Skeleton className="h-3 w-24" />
            </div>
          </div>
        )}

        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700 text-sm">
            {error}
          </div>
        )}

        {!isLoading && !error && !mentor && (
          <div className="flex flex-col items-center justify-center py-6 text-center">
            <div className="rounded-full bg-secondary-100 p-3 mb-3">
              <UserGroupIcon className="h-6 w-6 text-secondary-400" />
            </div>
            <p className="text-secondary-600">No mentor assigned yet</p>
            <p className="text-sm text-secondary-500 mt-1">
              A mentor will be assigned to guide your learning journey
            </p>
          </div>
        )}

        {!isLoading && !error && mentor && (
          <div className="space-y-4">
            <div className="flex items-center gap-4">
              <Avatar
                src={mentor.avatar_url}
                fallback={mentor.full_name}
                size="lg"
              />
              <div>
                <h3 className="font-medium text-secondary-900">{mentor.full_name}</h3>
                <p className="text-sm text-secondary-500">{mentor.department}</p>
              </div>
            </div>

            <div className="space-y-2 text-sm">
              <div className="flex items-center gap-2 text-secondary-600">
                <EnvelopeIcon className="h-4 w-4" />
                <a href={`mailto:${mentor.email}`} className="hover:text-primary-600">
                  {mentor.email}
                </a>
              </div>

              {mentor.available_hours && (
                <div className="flex items-center gap-2 text-secondary-600">
                  <CalendarIcon className="h-4 w-4" />
                  <span>Available: {mentor.available_hours}</span>
                </div>
              )}
            </div>

            <div className="flex gap-2 pt-2">
              <Button
                variant="outline"
                size="sm"
                className="flex-1"
                onClick={() => window.location.href = `mailto:${mentor.email}`}
              >
                <EnvelopeIcon className="mr-1 h-4 w-4" />
                Email
              </Button>
              {mentor.meeting_link && (
                <Button
                  variant="primary"
                  size="sm"
                  className="flex-1"
                  onClick={() => window.open(mentor.meeting_link, "_blank")}
                >
                  <VideoCameraIcon className="mr-1 h-4 w-4" />
                  Schedule
                </Button>
              )}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
