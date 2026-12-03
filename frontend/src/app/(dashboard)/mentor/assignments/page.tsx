"use client";

import { useState, useEffect, useCallback } from "react";
import { Card, CardHeader, CardTitle, CardContent, Button, Badge, Skeleton } from "@/components/ui";
import { DocumentTextIcon, MagnifyingGlassIcon } from "@heroicons/react/24/outline";
import { mentorService } from "@/services/mentorService";
import { useAuthStore } from "@/stores";
import { ROUTES } from "@/lib/constants";
import Link from "next/link";
import type { PendingAssignmentReview } from "@/types/mentor";

export default function MentorAssignmentsPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id ?? 1;
  const [reviews, setReviews] = useState<PendingAssignmentReview[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");

  const fetchReviews = useCallback(async () => {
    try {
      setIsLoading(true);
      const data = await mentorService.getPendingAssignmentReviews(tenantId);
      setReviews(data);
      setError(null);
    } catch (err) {
      setError("Failed to load assignment reviews");
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  }, [tenantId]);

  useEffect(() => {
    fetchReviews();
  }, [fetchReviews]);

  const filteredReviews = reviews.filter(
    (review) =>
      review.assignment_title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      review.trainee_name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  };

  return (
    <div className="p-6">
      <div className="mx-auto max-w-7xl">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-secondary-900">Assignment Reviews</h1>
          <p className="mt-1 text-secondary-600">
            Review and provide feedback on trainee submissions
          </p>
        </div>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <DocumentTextIcon className="h-5 w-5" />
              Pending Reviews
            </CardTitle>
            <div className="relative">
              <MagnifyingGlassIcon className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-secondary-400" />
              <input
                type="text"
                placeholder="Search assignments..."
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
                  <div key={i} className="rounded-lg border border-secondary-200 p-4">
                    <Skeleton className="h-5 w-48" />
                    <Skeleton className="mt-2 h-4 w-32" />
                    <Skeleton className="mt-2 h-4 w-24" />
                  </div>
                ))}
              </div>
            )}

            {error && (
              <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
                {error}
              </div>
            )}

            {!isLoading && !error && filteredReviews.length === 0 && (
              <div className="flex flex-col items-center justify-center py-12 text-center">
                <div className="rounded-full bg-green-100 p-4 mb-4">
                  <DocumentTextIcon className="h-10 w-10 text-green-500" />
                </div>
                <h3 className="font-medium text-secondary-900 text-lg">No Pending Reviews</h3>
                <p className="mt-2 text-secondary-500 max-w-md">
                  {searchQuery
                    ? "No assignments match your search criteria."
                    : "All assignment submissions have been reviewed. Great job!"}
                </p>
                <p className="mt-4 text-sm text-secondary-400">
                  Note: Assignment review requires instructor/admin role for grading. API pending implementation.
                </p>
              </div>
            )}

            {!isLoading && !error && filteredReviews.length > 0 && (
              <div className="space-y-4">
                {filteredReviews.map((review) => (
                  <div
                    key={review.id}
                    className="rounded-lg border border-secondary-200 p-4 transition-colors hover:bg-secondary-50"
                  >
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="font-medium text-secondary-900">{review.assignment_title}</p>
                        <p className="text-sm text-secondary-600">Submitted by {review.trainee_name}</p>
                      </div>
                      <div className="flex items-center gap-2">
                        {review.is_late && <Badge variant="error">Late</Badge>}
                        <Badge variant="warning">Pending</Badge>
                      </div>
                    </div>
                    <div className="mt-3 flex items-center justify-between text-sm">
                      <div className="text-secondary-500">
                        <span>Submitted: {formatDate(review.submitted_at)}</span>
                        {review.due_date && (
                          <span className="ml-4">Due: {formatDate(review.due_date)}</span>
                        )}
                        <span className="ml-4">Max Score: {review.max_score}</span>
                      </div>
                      <Link href={`${ROUTES.MENTOR.ASSIGNMENTS}/${review.assignment_id}/submissions/${review.id}`}>
                        <Button variant="primary" size="sm">
                          Review Submission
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
