"use client";

import { useState, useEffect, useCallback } from "react";
import { Card, CardHeader, CardTitle, CardContent, Avatar, Button, Skeleton, Badge } from "@/components/ui";
import { UserGroupIcon, MagnifyingGlassIcon, EnvelopeIcon } from "@heroicons/react/24/outline";
import { mentorService } from "@/services/mentorService";
import { useAuthStore } from "@/stores";
import { ROUTES } from "@/lib/constants";
import Link from "next/link";
import type { TraineeInfo } from "@/types/mentor";

export default function MentorTraineesPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id ?? 1;
  const [trainees, setTrainees] = useState<TraineeInfo[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");

  const fetchTrainees = useCallback(async () => {
    try {
      setIsLoading(true);
      const data = await mentorService.getTrainees(tenantId);
      setTrainees(data);
      setError(null);
    } catch (err) {
      setError("Failed to load trainees");
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  }, [tenantId]);

  useEffect(() => {
    fetchTrainees();
  }, [fetchTrainees]);

  const filteredTrainees = trainees.filter(
    (trainee) =>
      trainee.full_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      trainee.email.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="p-6">
      <div className="mx-auto max-w-7xl">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-secondary-900">My Trainees</h1>
          <p className="mt-1 text-secondary-600">
            View and manage your assigned trainees
          </p>
        </div>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <UserGroupIcon className="h-5 w-5" />
              Assigned Trainees
            </CardTitle>
            <div className="relative">
              <MagnifyingGlassIcon className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-secondary-400" />
              <input
                type="text"
                placeholder="Search trainees..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="rounded-lg border border-secondary-300 py-2 pl-9 pr-4 text-sm focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500"
              />
            </div>
          </CardHeader>
          <CardContent>
            {isLoading && (
              <div className="space-y-4">
                {[1, 2, 3, 4, 5].map((i) => (
                  <div key={i} className="flex items-center gap-4 rounded-lg border border-secondary-200 p-4">
                    <Skeleton className="h-12 w-12 rounded-full" />
                    <div className="flex-1">
                      <Skeleton className="h-5 w-32" />
                      <Skeleton className="mt-1 h-4 w-48" />
                    </div>
                    <Skeleton className="h-9 w-24" />
                  </div>
                ))}
              </div>
            )}

            {error && (
              <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
                {error}
              </div>
            )}

            {!isLoading && !error && filteredTrainees.length === 0 && (
              <div className="flex flex-col items-center justify-center py-12 text-center">
                <div className="rounded-full bg-secondary-100 p-4 mb-4">
                  <UserGroupIcon className="h-10 w-10 text-secondary-400" />
                </div>
                <h3 className="font-medium text-secondary-900 text-lg">No Trainees Found</h3>
                <p className="mt-2 text-secondary-500 max-w-md">
                  {searchQuery
                    ? "No trainees match your search criteria."
                    : "You don't have any trainees assigned yet. Contact an administrator to get trainees assigned to you."}
                </p>
                <p className="mt-4 text-sm text-secondary-400">
                  Note: Mentor-trainee assignment API is pending implementation.
                </p>
              </div>
            )}

            {!isLoading && !error && filteredTrainees.length > 0 && (
              <div className="space-y-4">
                {filteredTrainees.map((trainee) => (
                  <div
                    key={trainee.id}
                    className="flex items-center gap-4 rounded-lg border border-secondary-200 p-4 transition-colors hover:bg-secondary-50"
                  >
                    <Avatar
                      src={trainee.avatar_url || undefined}
                      fallback={trainee.full_name}
                      size="lg"
                    />
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        <p className="font-medium text-secondary-900">{trainee.full_name}</p>
                        <Badge variant={trainee.is_active ? "success" : "default"}>
                          {trainee.is_active ? "Active" : "Inactive"}
                        </Badge>
                      </div>
                      <p className="text-sm text-secondary-500">{trainee.email}</p>
                      <p className="text-sm text-secondary-400">
                        {trainee.department || "No department"} &bull; Assigned{" "}
                        {new Date(trainee.assigned_at).toLocaleDateString()}
                      </p>
                      <div className="mt-2 flex items-center gap-4 text-xs text-secondary-500">
                        <span>{trainee.progress_summary.enrolled_paths} paths enrolled</span>
                        <span>{trainee.progress_summary.completed_courses} courses completed</span>
                        <span>{trainee.progress_summary.pending_assignments} pending assignments</span>
                        <span>Avg score: {trainee.progress_summary.average_score.toFixed(0)}%</span>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => (window.location.href = `mailto:${trainee.email}`)}
                      >
                        <EnvelopeIcon className="h-4 w-4" />
                      </Button>
                      <Link href={`${ROUTES.MENTOR.TRAINEES}/${trainee.user_id}`}>
                        <Button variant="outline" size="sm">
                          View Progress
                        </Button>
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
