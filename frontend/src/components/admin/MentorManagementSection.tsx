"use client";

import { Card, CardHeader, CardTitle, CardContent, Button, Badge, Skeleton } from "@/components/ui";
import { UserGroupIcon } from "@heroicons/react/24/outline";
import type { MentorOverview } from "@/types/admin";

interface MentorManagementSectionProps {
  mentors: MentorOverview[];
  isLoading: boolean;
}

export function MentorManagementSection({
  mentors,
  isLoading,
}: MentorManagementSectionProps) {
  const displayMentors = mentors.slice(0, 5);

  const formatDate = (dateString: string | null) => {
    if (!dateString) return "Never";
    return new Date(dateString).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
    });
  };

  if (isLoading) {
    return (
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <UserGroupIcon className="h-5 w-5" />
            Mentor Management
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="rounded-lg border border-secondary-200 p-4">
                <div className="flex items-center gap-3">
                  <Skeleton className="h-10 w-10 rounded-full" />
                  <div>
                    <Skeleton className="h-4 w-32" />
                    <Skeleton className="mt-1 h-3 w-48" />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="mb-8">
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <UserGroupIcon className="h-5 w-5" />
          Mentor Management
        </CardTitle>
        <Button variant="outline" size="sm" disabled>
          View All Mentors
        </Button>
      </CardHeader>
      <CardContent>
        {displayMentors.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-4">
              <UserGroupIcon className="h-8 w-8 text-secondary-400" />
            </div>
            <p className="mt-3 font-medium text-secondary-900">Mentor Data Unavailable</p>
            <p className="mt-1 text-sm text-secondary-500">
              Mentor management API is pending implementation.
            </p>
            <p className="mt-2 text-xs text-secondary-400">
              See docs/MISSING_APIS_PHASE_7_5.md for details.
            </p>
          </div>
        )}

        {displayMentors.length > 0 && (
          <div className="space-y-3">
            {displayMentors.map((mentor) => (
              <div
                key={mentor.id}
                className="rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-purple-100 text-purple-700 font-medium">
                      {mentor.full_name[0]?.toUpperCase() || "M"}
                    </div>
                    <div>
                      <p className="font-medium text-secondary-900">{mentor.full_name}</p>
                      <p className="text-sm text-secondary-500">{mentor.email}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className="text-center">
                      <p className="text-lg font-bold text-secondary-900">
                        {mentor.assigned_trainees}
                      </p>
                      <p className="text-xs text-secondary-500">Trainees</p>
                    </div>
                    <div className="text-center">
                      <p className="text-lg font-bold text-secondary-900">
                        {mentor.pending_reviews}
                      </p>
                      <p className="text-xs text-secondary-500">Pending</p>
                    </div>
                    <Badge variant={mentor.active_trainees > 0 ? "success" : "default"}>
                      {mentor.active_trainees > 0 ? "Active" : "Idle"}
                    </Badge>
                  </div>
                </div>
                <div className="mt-3 flex items-center justify-between text-sm text-secondary-500">
                  <span>Department: {mentor.department || "Not assigned"}</span>
                  <span>Last active: {formatDate(mentor.last_active_at)}</span>
                </div>
              </div>
            ))}
          </div>
        )}

        {mentors.length > 5 && (
          <div className="mt-4 text-center">
            <Button variant="ghost" size="sm" disabled>
              View all {mentors.length} mentors
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
