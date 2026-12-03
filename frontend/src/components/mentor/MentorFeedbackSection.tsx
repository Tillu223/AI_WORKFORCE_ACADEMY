"use client";

import Link from "next/link";
import { Card, CardHeader, CardTitle, CardContent, Avatar, Button, Skeleton } from "@/components/ui";
import { ChatBubbleLeftRightIcon, ChevronRightIcon } from "@heroicons/react/24/outline";
import { ROUTES } from "@/lib/constants";
import type { MentorFeedbackResponse } from "@/types/mentor";

interface MentorFeedbackSectionProps {
  feedbackHistory: MentorFeedbackResponse[];
  isLoading: boolean;
  error?: string | null;
}

function formatDate(dateString: string): string {
  return new Date(dateString).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}

export function MentorFeedbackSection({ feedbackHistory, isLoading, error }: MentorFeedbackSectionProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <ChatBubbleLeftRightIcon className="h-5 w-5" />
          Recent Feedback
        </CardTitle>
        {feedbackHistory.length > 0 && (
          <Link href={ROUTES.MENTOR.FEEDBACK}>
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
              <div key={i} className="flex gap-3">
                <Skeleton className="h-8 w-8 rounded-full" />
                <div className="flex-1">
                  <Skeleton className="h-4 w-32" />
                  <Skeleton className="mt-1 h-3 w-full" />
                  <Skeleton className="mt-1 h-3 w-20" />
                </div>
              </div>
            ))}
          </div>
        )}

        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700 text-sm">
            {error}
          </div>
        )}

        {!isLoading && !error && feedbackHistory.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-3 mb-3">
              <ChatBubbleLeftRightIcon className="h-8 w-8 text-secondary-400" />
            </div>
            <h3 className="font-medium text-secondary-900">No Feedback Yet</h3>
            <p className="mt-1 text-sm text-secondary-500 max-w-xs">
              Your feedback history will appear here as you provide guidance to your trainees.
            </p>
            <p className="mt-3 text-xs text-secondary-400">
              Note: Mentor feedback API is pending implementation.
            </p>
          </div>
        )}

        {!isLoading && !error && feedbackHistory.length > 0 && (
          <div className="space-y-4">
            {feedbackHistory.slice(0, 5).map((feedback) => (
              <div
                key={feedback.id}
                className="flex gap-3 rounded-lg border border-secondary-200 p-3"
              >
                <Avatar
                  fallback={feedback.trainee_name ?? undefined}
                  size="sm"
                />
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-secondary-900 text-sm">
                    {feedback.trainee_name}
                  </p>
                  <p className="text-sm text-secondary-600 line-clamp-2">
                    {feedback.content}
                  </p>
                  <p className="mt-1 text-xs text-secondary-400">
                    {formatDate(feedback.created_at)}
                  </p>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
