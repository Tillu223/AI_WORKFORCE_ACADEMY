"use client";

import Link from "next/link";
import { Card, CardHeader, CardTitle, CardContent, Avatar, Button, Skeleton } from "@/components/ui";
import { UserGroupIcon, ChevronRightIcon, EnvelopeIcon } from "@heroicons/react/24/outline";
import { ROUTES } from "@/lib/constants";
import type { TraineeInfo } from "@/types/mentor";

interface MyTraineesProps {
  trainees: TraineeInfo[];
  isLoading: boolean;
  error?: string | null;
}

export function MyTrainees({ trainees, isLoading, error }: MyTraineesProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <UserGroupIcon className="h-5 w-5" />
          My Trainees
        </CardTitle>
        {trainees.length > 0 && (
          <Link href={ROUTES.MENTOR.TRAINEES}>
            <Button variant="ghost" size="sm">
              View All
              <ChevronRightIcon className="ml-1 h-4 w-4" />
            </Button>
          </Link>
        )}
      </CardHeader>
      <CardContent>
        {isLoading && (
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="flex items-center gap-4">
                <Skeleton className="h-10 w-10 rounded-full" />
                <div className="flex-1">
                  <Skeleton className="h-4 w-32" />
                  <Skeleton className="mt-1 h-3 w-24" />
                </div>
                <Skeleton className="h-8 w-20" />
              </div>
            ))}
          </div>
        )}

        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700 text-sm">
            {error}
          </div>
        )}

        {!isLoading && !error && trainees.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-3 mb-3">
              <UserGroupIcon className="h-8 w-8 text-secondary-400" />
            </div>
            <h3 className="font-medium text-secondary-900">No Trainees Assigned</h3>
            <p className="mt-1 text-sm text-secondary-500 max-w-xs">
              You don&apos;t have any trainees assigned yet. Contact your administrator to get trainees assigned to you.
            </p>
            <p className="mt-3 text-xs text-secondary-400">
              Note: Mentor-trainee assignment API is pending implementation.
            </p>
          </div>
        )}

        {!isLoading && !error && trainees.length > 0 && (
          <div className="space-y-4">
            {trainees.slice(0, 5).map((trainee) => (
              <div
                key={trainee.id}
                className="flex items-center gap-4 rounded-lg border border-secondary-200 p-3 transition-colors hover:bg-secondary-50"
              >
                <Avatar
                  src={trainee.avatar_url || undefined}
                  fallback={trainee.full_name}
                  size="md"
                />
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-secondary-900 truncate">
                    {trainee.full_name}
                  </p>
                  <p className="text-sm text-secondary-500 truncate">
                    {trainee.department || "No department"}
                  </p>
                  <div className="mt-1 flex items-center gap-3 text-xs text-secondary-400">
                    <span>{trainee.progress_summary.enrolled_paths} paths</span>
                    <span>{trainee.progress_summary.pending_assignments} pending</span>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => window.location.href = `mailto:${trainee.email}`}
                  >
                    <EnvelopeIcon className="h-4 w-4" />
                  </Button>
                  <Link href={`${ROUTES.MENTOR.TRAINEES}/${trainee.user_id}`}>
                    <Button variant="outline" size="sm">
                      View
                    </Button>
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
