"use client";

import { useState, useEffect, useCallback } from "react";
import { Card, CardHeader, CardTitle, CardContent, Avatar, Badge, Skeleton } from "@/components/ui";
import { ChatBubbleLeftRightIcon } from "@heroicons/react/24/outline";
import { mentorService } from "@/services/mentorService";
import { useAuthStore } from "@/stores";
import type { MentorFeedback } from "@/types/mentor";

export default function MentorFeedbackPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id ?? 1;
  const [feedbackHistory, setFeedbackHistory] = useState<MentorFeedback[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchFeedback = useCallback(async () => {
    try {
      setIsLoading(true);
      const data = await mentorService.getFeedback(tenantId);
      setFeedbackHistory(data);
      setError(null);
    } catch (err) {
      setError("Failed to load feedback history");
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  }, [tenantId]);

  useEffect(() => {
    fetchFeedback();
  }, [fetchFeedback]);

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "numeric",
      minute: "2-digit",
    });
  };

  const feedbackTypeColors: Record<string, "info" | "success" | "default"> = {
    progress: "info",
    recommendation: "success",
    general: "default",
  };

  return (
    <div className="p-6">
      <div className="mx-auto max-w-7xl">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-secondary-900">Feedback History</h1>
          <p className="mt-1 text-secondary-600">
            View and manage feedback you&apos;ve provided to trainees
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <ChatBubbleLeftRightIcon className="h-5 w-5" />
              All Feedback
            </CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading && (
              <div className="space-y-4">
                {[1, 2, 3, 4, 5].map((i) => (
                  <div key={i} className="flex gap-4 rounded-lg border border-secondary-200 p-4">
                    <Skeleton className="h-10 w-10 rounded-full" />
                    <div className="flex-1">
                      <Skeleton className="h-4 w-32" />
                      <Skeleton className="mt-2 h-16 w-full" />
                      <Skeleton className="mt-2 h-3 w-24" />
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

            {!isLoading && !error && feedbackHistory.length === 0 && (
              <div className="flex flex-col items-center justify-center py-12 text-center">
                <div className="rounded-full bg-secondary-100 p-4 mb-4">
                  <ChatBubbleLeftRightIcon className="h-10 w-10 text-secondary-400" />
                </div>
                <h3 className="font-medium text-secondary-900 text-lg">No Feedback Yet</h3>
                <p className="mt-2 text-secondary-500 max-w-md">
                  Your feedback history will appear here as you provide guidance to your trainees.
                </p>
                <p className="mt-4 text-sm text-secondary-400">
                  Note: Mentor feedback API is pending implementation.
                </p>
              </div>
            )}

            {!isLoading && !error && feedbackHistory.length > 0 && (
              <div className="space-y-4">
                {feedbackHistory.map((feedback) => (
                  <div
                    key={feedback.id}
                    className="flex gap-4 rounded-lg border border-secondary-200 p-4"
                  >
                    <Avatar fallback={feedback.trainee_name} size="md" />
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <p className="font-medium text-secondary-900">{feedback.trainee_name}</p>
                        <Badge variant={feedbackTypeColors[feedback.feedback_type] || "default"}>
                          {feedback.feedback_type}
                        </Badge>
                        {feedback.is_private && (
                          <Badge variant="default">Private</Badge>
                        )}
                      </div>
                      <p className="mt-2 text-secondary-700 whitespace-pre-wrap">
                        {feedback.content}
                      </p>
                      <p className="mt-2 text-xs text-secondary-400">
                        {formatDate(feedback.created_at)}
                      </p>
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
