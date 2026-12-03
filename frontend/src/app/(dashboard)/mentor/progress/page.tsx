"use client";

import { useState, useEffect, useCallback } from "react";
import { Card, CardHeader, CardTitle, CardContent, Skeleton } from "@/components/ui";
import { ChartBarIcon, UserGroupIcon } from "@heroicons/react/24/outline";
import { mentorService } from "@/services/mentorService";
import { useAuthStore } from "@/stores";
import type { TraineeInfo } from "@/types/mentor";

export default function MentorProgressPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id ?? 1;
  const [trainees, setTrainees] = useState<TraineeInfo[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchTrainees = useCallback(async () => {
    try {
      setIsLoading(true);
      const data = await mentorService.getTrainees(tenantId);
      setTrainees(data);
      setError(null);
    } catch (err) {
      setError("Failed to load trainee progress");
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  }, [tenantId]);

  useEffect(() => {
    fetchTrainees();
  }, [fetchTrainees]);

  return (
    <div className="p-6">
      <div className="mx-auto max-w-7xl">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-secondary-900">Progress Monitoring</h1>
          <p className="mt-1 text-secondary-600">
            Track your trainees&apos; learning progress and performance
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <ChartBarIcon className="h-5 w-5" />
              Trainee Progress Overview
            </CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading && (
              <div className="space-y-6">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="rounded-lg border border-secondary-200 p-4">
                    <Skeleton className="h-5 w-32" />
                    <Skeleton className="mt-3 h-3 w-full rounded-full" />
                    <div className="mt-3 grid grid-cols-4 gap-4">
                      <Skeleton className="h-16" />
                      <Skeleton className="h-16" />
                      <Skeleton className="h-16" />
                      <Skeleton className="h-16" />
                    </div>
                  </div>
                ))}
              </div>
            )}

            {error && (
              <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
                {error}
              </div>
            )}

            {!isLoading && !error && trainees.length === 0 && (
              <div className="flex flex-col items-center justify-center py-12 text-center">
                <div className="rounded-full bg-secondary-100 p-4 mb-4">
                  <UserGroupIcon className="h-10 w-10 text-secondary-400" />
                </div>
                <h3 className="font-medium text-secondary-900 text-lg">No Progress Data</h3>
                <p className="mt-2 text-secondary-500 max-w-md">
                  Progress monitoring will be available once trainees are assigned and start their learning journeys.
                </p>
                <p className="mt-4 text-sm text-secondary-400">
                  Note: Mentor-trainee relationship and progress tracking APIs are pending implementation.
                </p>
              </div>
            )}

            {!isLoading && !error && trainees.length > 0 && (
              <div className="space-y-6">
                {trainees.map((trainee) => {
                  const progress = trainee.progress_summary;
                  return (
                    <div key={trainee.id} className="rounded-lg border border-secondary-200 p-4">
                      <div className="flex items-center justify-between mb-3">
                        <h3 className="font-medium text-secondary-900">{trainee.full_name}</h3>
                        <span className="text-sm font-medium text-primary-600">
                          {progress.average_score.toFixed(0)}% avg
                        </span>
                      </div>
                      <div className="h-2 w-full overflow-hidden rounded-full bg-secondary-200">
                        <div
                          className="h-full rounded-full bg-primary-600 transition-all"
                          style={{ width: `${Math.min(progress.average_score, 100)}%` }}
                        />
                      </div>
                      <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
                        <div className="rounded-lg bg-secondary-50 p-3 text-center">
                          <p className="text-2xl font-semibold text-secondary-900">
                            {progress.enrolled_paths}
                          </p>
                          <p className="text-xs text-secondary-500">Paths Enrolled</p>
                        </div>
                        <div className="rounded-lg bg-secondary-50 p-3 text-center">
                          <p className="text-2xl font-semibold text-secondary-900">
                            {progress.completed_courses}
                          </p>
                          <p className="text-xs text-secondary-500">Courses Done</p>
                        </div>
                        <div className="rounded-lg bg-secondary-50 p-3 text-center">
                          <p className="text-2xl font-semibold text-secondary-900">
                            {progress.pending_assignments}
                          </p>
                          <p className="text-xs text-secondary-500">Pending Tasks</p>
                        </div>
                        <div className="rounded-lg bg-secondary-50 p-3 text-center">
                          <p className="text-2xl font-semibold text-secondary-900">
                            {progress.average_score.toFixed(0)}%
                          </p>
                          <p className="text-xs text-secondary-500">Avg Score</p>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
