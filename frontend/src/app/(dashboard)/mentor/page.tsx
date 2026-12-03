"use client";

import { useState, useEffect, useCallback } from "react";
import {
  MentorWelcomeHeader,
  MentoringOverview,
  MyTrainees,
  TraineeProgressMonitoring,
  AssignmentReviews,
  MentorFeedbackSection,
  EscalationsSupport,
  RecentMentoringActivity,
} from "@/components/mentor";
import { mentorService } from "@/services/mentorService";
import { useAuthStore } from "@/stores";
import type {
  MentorDashboardStats,
  TraineeInfo,
  PendingAssignmentReview,
  MentorFeedbackResponse,
  SupportRequestMentorResponse,
  MentorActivity,
} from "@/types/mentor";

interface DashboardState {
  stats: MentorDashboardStats | null;
  trainees: TraineeInfo[];
  pendingReviews: PendingAssignmentReview[];
  feedbackHistory: MentorFeedbackResponse[];
  supportRequests: SupportRequestMentorResponse[];
  recentActivity: MentorActivity[];
}

interface LoadingState {
  stats: boolean;
  trainees: boolean;
  reviews: boolean;
  feedback: boolean;
  support: boolean;
  activity: boolean;
}

interface ErrorState {
  stats: string | null;
  trainees: string | null;
  reviews: string | null;
  feedback: string | null;
  support: string | null;
  activity: string | null;
}

export default function MentorDashboardPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id ?? 1;

  const [data, setData] = useState<DashboardState>({
    stats: null,
    trainees: [],
    pendingReviews: [],
    feedbackHistory: [],
    supportRequests: [],
    recentActivity: [],
  });

  const [loading, setLoading] = useState<LoadingState>({
    stats: true,
    trainees: true,
    reviews: true,
    feedback: true,
    support: true,
    activity: true,
  });

  const [errors, setErrors] = useState<ErrorState>({
    stats: null,
    trainees: null,
    reviews: null,
    feedback: null,
    support: null,
    activity: null,
  });

  const fetchDashboardData = useCallback(async () => {
    const results = await Promise.allSettled([
      mentorService.getStats(tenantId),
      mentorService.getTrainees(tenantId),
      mentorService.getPendingAssignmentReviews(tenantId),
      mentorService.getMyFeedback(),
      mentorService.getMySupportRequests(),
      mentorService.getActivity(tenantId),
    ]);

    const [statsResult, traineesResult, reviewsResult, feedbackResult, supportResult, activityResult] = results;

    setData({
      stats: statsResult.status === "fulfilled" ? statsResult.value : null,
      trainees: traineesResult.status === "fulfilled" ? traineesResult.value : [],
      pendingReviews: reviewsResult.status === "fulfilled" ? reviewsResult.value : [],
      feedbackHistory: feedbackResult.status === "fulfilled" ? feedbackResult.value : [],
      supportRequests: supportResult.status === "fulfilled" ? supportResult.value : [],
      recentActivity: activityResult.status === "fulfilled" ? activityResult.value : [],
    });

    setErrors({
      stats: statsResult.status === "rejected" ? "Failed to load stats" : null,
      trainees: traineesResult.status === "rejected" ? "Failed to load trainees" : null,
      reviews: reviewsResult.status === "rejected" ? "Failed to load reviews" : null,
      feedback: feedbackResult.status === "rejected" ? "Failed to load feedback" : null,
      support: supportResult.status === "rejected" ? "Failed to load support requests" : null,
      activity: activityResult.status === "rejected" ? "Failed to load activity" : null,
    });

    setLoading({
      stats: false,
      trainees: false,
      reviews: false,
      feedback: false,
      support: false,
      activity: false,
    });
  }, [tenantId]);

  useEffect(() => {
    fetchDashboardData();
  }, [fetchDashboardData]);

  const isInitialLoading = Object.values(loading).some((l) => l);

  return (
    <div className="p-6">
      <div className="mx-auto max-w-7xl space-y-6">
        {/* Welcome Header */}
        <MentorWelcomeHeader isLoading={isInitialLoading} />

        {/* Mentoring Overview Stats */}
        <MentoringOverview
          stats={data.stats}
          isLoading={loading.stats}
          error={errors.stats}
        />

        {/* Two Column Layout for Trainees and Progress */}
        <div className="grid gap-6 lg:grid-cols-2">
          <MyTrainees
            trainees={data.trainees}
            isLoading={loading.trainees}
            error={errors.trainees}
          />
          <TraineeProgressMonitoring
            trainees={data.trainees}
            isLoading={loading.trainees}
            error={errors.trainees}
          />
        </div>

        {/* Assignment Reviews and Feedback */}
        <div className="grid gap-6 lg:grid-cols-2">
          <AssignmentReviews
            reviews={data.pendingReviews}
            isLoading={loading.reviews}
            error={errors.reviews}
          />
          <MentorFeedbackSection
            feedbackHistory={data.feedbackHistory}
            isLoading={loading.feedback}
            error={errors.feedback}
          />
        </div>

        {/* Escalations and Recent Activity */}
        <div className="grid gap-6 lg:grid-cols-2">
          <EscalationsSupport
            supportRequests={data.supportRequests}
            isLoading={loading.support}
            error={errors.support}
          />
          <RecentMentoringActivity
            activities={data.recentActivity}
            isLoading={loading.activity}
            error={errors.activity}
          />
        </div>
      </div>
    </div>
  );
}
