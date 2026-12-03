"use client";

import Link from "next/link";
import { Card, CardHeader, CardTitle, CardContent, Button, Skeleton } from "@/components/ui";
import { ChartBarIcon, ChevronRightIcon } from "@heroicons/react/24/outline";
import { ROUTES } from "@/lib/constants";
import type { TraineeInfo } from "@/types/mentor";

interface TraineeProgressMonitoringProps {
  trainees: TraineeInfo[];
  isLoading: boolean;
  error?: string | null;
}

export function TraineeProgressMonitoring({ trainees, isLoading, error }: TraineeProgressMonitoringProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <ChartBarIcon className="h-5 w-5" />
          Trainee Progress
        </CardTitle>
        {trainees.length > 0 && (
          <Link href={ROUTES.MENTOR.PROGRESS}>
            <Button variant="ghost" size="sm">
              Full Report
              <ChevronRightIcon className="ml-1 h-4 w-4" />
            </Button>
          </Link>
        )}
      </CardHeader>
      <CardContent>
        {isLoading && (
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="rounded-lg border border-secondary-200 p-4">
                <Skeleton className="h-4 w-32" />
                <Skeleton className="mt-2 h-2 w-full rounded-full" />
                <Skeleton className="mt-2 h-3 w-48" />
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
              <ChartBarIcon className="h-8 w-8 text-secondary-400" />
            </div>
            <h3 className="font-medium text-secondary-900">No Progress Data</h3>
            <p className="mt-1 text-sm text-secondary-500 max-w-xs">
              Progress monitoring will be available once trainees are assigned and start their learning journeys.
            </p>
          </div>
        )}

        {!isLoading && !error && trainees.length > 0 && (
          <div className="space-y-4">
            {trainees.slice(0, 5).map((trainee) => {
              const progressPercent = trainee.progress_summary.average_score || 0;
              return (
                <div
                  key={trainee.id}
                  className="rounded-lg border border-secondary-200 p-4"
                >
                  <div className="flex items-center justify-between">
                    <p className="font-medium text-secondary-900">{trainee.full_name}</p>
                    <span className="text-sm font-medium text-primary-600">
                      {progressPercent.toFixed(0)}%
                    </span>
                  </div>
                  <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-secondary-200">
                    <div
                      className="h-full rounded-full bg-primary-600 transition-all"
                      style={{ width: `${Math.min(progressPercent, 100)}%` }}
                    />
                  </div>
                  <div className="mt-2 flex items-center gap-4 text-xs text-secondary-500">
                    <span>{trainee.progress_summary.completed_courses} courses completed</span>
                    <span>{trainee.progress_summary.enrolled_paths} paths enrolled</span>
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
