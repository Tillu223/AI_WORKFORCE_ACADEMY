"use client";

import Link from "next/link";
import { Card, CardHeader, CardTitle, CardContent, Button, Badge, Skeleton } from "@/components/ui";
import { DocumentTextIcon, ChevronRightIcon, ClockIcon } from "@heroicons/react/24/outline";
import { ROUTES } from "@/lib/constants";
import type { PendingAssignmentReview } from "@/types/mentor";

interface AssignmentReviewsProps {
  reviews: PendingAssignmentReview[];
  isLoading: boolean;
  error?: string | null;
}

function formatDate(dateString: string): string {
  return new Date(dateString).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

function getDaysAgo(dateString: string): number {
  const submitted = new Date(dateString);
  const now = new Date();
  return Math.floor((now.getTime() - submitted.getTime()) / (1000 * 60 * 60 * 24));
}

export function AssignmentReviews({ reviews, isLoading, error }: AssignmentReviewsProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <DocumentTextIcon className="h-5 w-5" />
          Assignment Reviews
        </CardTitle>
        {reviews.length > 0 && (
          <Link href={ROUTES.MENTOR.ASSIGNMENTS}>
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
              <div key={i} className="rounded-lg border border-secondary-200 p-4">
                <Skeleton className="h-4 w-48" />
                <Skeleton className="mt-2 h-3 w-32" />
                <Skeleton className="mt-2 h-3 w-24" />
              </div>
            ))}
          </div>
        )}

        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700 text-sm">
            {error}
          </div>
        )}

        {!isLoading && !error && reviews.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-3 mb-3">
              <DocumentTextIcon className="h-8 w-8 text-secondary-400" />
            </div>
            <h3 className="font-medium text-secondary-900">No Pending Reviews</h3>
            <p className="mt-1 text-sm text-secondary-500 max-w-xs">
              There are no assignment submissions awaiting your review.
            </p>
            <p className="mt-3 text-xs text-secondary-400">
              Note: Assignment review requires instructor/admin role for grading.
            </p>
          </div>
        )}

        {!isLoading && !error && reviews.length > 0 && (
          <div className="space-y-4">
            {reviews.slice(0, 5).map((review) => {
              const daysAgo = getDaysAgo(review.submitted_at);
              return (
                <div
                  key={review.id}
                  className="rounded-lg border border-secondary-200 p-4 transition-colors hover:bg-secondary-50"
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <p className="font-medium text-secondary-900">{review.assignment_title}</p>
                      <p className="text-sm text-secondary-600">{review.trainee_name}</p>
                    </div>
                    {daysAgo > 2 && (
                      <Badge variant="warning" className="flex items-center gap-1">
                        <ClockIcon className="h-3 w-3" />
                        {daysAgo}d ago
                      </Badge>
                    )}
                  </div>
                  <div className="mt-2 flex items-center justify-between text-sm">
                    <span className="text-secondary-500">
                      Submitted {formatDate(review.submitted_at)}
                    </span>
                    <Link href={`${ROUTES.MENTOR.ASSIGNMENTS}/${review.assignment_id}/submissions/${review.id}`}>
                      <Button variant="outline" size="sm">
                        Review
                      </Button>
                    </Link>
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
