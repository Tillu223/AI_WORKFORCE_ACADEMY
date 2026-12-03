"use client";

import { useState, useEffect, useCallback } from "react";
import { useAuthStore } from "@/stores";
import {
  WelcomeHeader,
  StatsOverview,
  MyLearning,
  RecommendedLearning,
  AssignmentsQuizzes,
  RecentActivity,
  AIAssistant,
  MentorSupport,
} from "@/components/trainee";
import { learningService, chatService } from "@/services/learningService";
import type {
  TraineeDashboardStats,
  EnrolledLearningPath,
  LearningPath,
  Assignment,
  Assessment,
  RecentActivity as RecentActivityType,
  MentorInfo,
} from "@/types/learning";

export default function TraineeDashboard() {
  const { user } = useAuthStore();

  const [isLoading, setIsLoading] = useState(true);
  const [stats, setStats] = useState<TraineeDashboardStats | null>(null);
  const [enrolledPaths, setEnrolledPaths] = useState<EnrolledLearningPath[]>([]);
  const [recommendedPaths, setRecommendedPaths] = useState<LearningPath[]>([]);
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [assessments, setAssessments] = useState<Assessment[]>([]);
  const [recentActivity, setRecentActivity] = useState<RecentActivityType[]>([]);
  const [mentor, setMentor] = useState<MentorInfo | null>(null);
  const [enrollingPathId, setEnrollingPathId] = useState<number | null>(null);

  const [errors, setErrors] = useState({
    stats: null as string | null,
    enrolledPaths: null as string | null,
    recommendedPaths: null as string | null,
    assignments: null as string | null,
    assessments: null as string | null,
    activity: null as string | null,
    mentor: null as string | null,
  });

  const fetchDashboardData = useCallback(async () => {
    if (!user?.tenant_id) return;

    setIsLoading(true);

    const results = await Promise.allSettled([
      learningService.getLearningPaths(user.tenant_id),
      learningService.getAssignments(user.tenant_id),
    ]);

    const [pathsResult, assignmentsResult] = results;

    if (pathsResult.status === "fulfilled") {
      const allPaths = pathsResult.value;
      const publishedPaths = allPaths.filter((p) => p.is_published);
      setRecommendedPaths(publishedPaths.slice(0, 5));
      setEnrolledPaths([]);
    } else {
      setErrors((prev) => ({ ...prev, recommendedPaths: "Failed to load learning paths" }));
    }

    if (assignmentsResult.status === "fulfilled") {
      const publishedAssignments = assignmentsResult.value.filter(
        (a: Assignment) => a.is_published
      );
      setAssignments(publishedAssignments);
    } else {
      setErrors((prev) => ({ ...prev, assignments: "Failed to load assignments" }));
    }

    setAssessments([]);

    const mockStats: TraineeDashboardStats = {
      total_enrolled_paths: 0,
      completed_courses: 0,
      average_quiz_score: 0,
      upcoming_deadlines: assignments.filter((a) => a.due_date).length,
      total_chat_sessions: 0,
      achievements_earned: 0,
    };
    setStats(mockStats);

    setRecentActivity([]);
    setMentor(null);

    setIsLoading(false);
  }, [user?.tenant_id, assignments]);

  useEffect(() => {
    fetchDashboardData();
  }, [fetchDashboardData]);

  const handleEnroll = async (pathId: number) => {
    if (!user?.id) return;

    setEnrollingPathId(pathId);
    try {
      await learningService.enrollInPath(pathId, user.id);
      const enrolledPath = recommendedPaths.find((p) => p.id === pathId);
      if (enrolledPath) {
        const newEnrolled: EnrolledLearningPath = {
          ...enrolledPath,
          progress_percentage: 0,
          courses_completed: 0,
          total_courses: 0,
          enrolled_at: new Date().toISOString(),
          last_accessed_at: new Date().toISOString(),
        };
        setEnrolledPaths((prev) => [...prev, newEnrolled]);
        setRecommendedPaths((prev) => prev.filter((p) => p.id !== pathId));
      }
    } catch {
      console.error("Failed to enroll in path");
    } finally {
      setEnrollingPathId(null);
    }
  };

  const handleSendChatMessage = async (message: string): Promise<string> => {
    if (!user?.tenant_id || !user?.id) {
      throw new Error("User not authenticated");
    }

    try {
      const sessions = await chatService.getSessions(user.id, user.tenant_id);
      let sessionId: number;

      if (sessions.length > 0 && sessions[0].is_active) {
        sessionId = sessions[0].id;
      } else {
        const newSession = await chatService.createSession(
          user.tenant_id,
          user.id,
          "Dashboard Chat",
          "trainee_dashboard"
        );
        sessionId = newSession.id;
      }

      const response = await chatService.sendMessage(sessionId, user.tenant_id, {
        message,
        use_rag: true,
      });
      return response.assistant_message;
    } catch {
      throw new Error("Failed to send message");
    }
  };

  const overallProgress =
    enrolledPaths.length > 0
      ? Math.round(
          enrolledPaths.reduce((sum, p) => sum + p.progress_percentage, 0) / enrolledPaths.length
        )
      : 0;

  return (
    <div className="space-y-6 p-6">
      <WelcomeHeader overallProgress={overallProgress} isLoading={isLoading} />

      <StatsOverview stats={stats} isLoading={isLoading} error={errors.stats} />

      <div className="grid gap-6 lg:grid-cols-2">
        <MyLearning
          enrolledPaths={enrolledPaths}
          isLoading={isLoading}
          error={errors.enrolledPaths}
        />

        <RecommendedLearning
          paths={recommendedPaths}
          isLoading={isLoading}
          error={errors.recommendedPaths}
          onEnroll={handleEnroll}
          enrollingPathId={enrollingPathId}
        />
      </div>

      <AssignmentsQuizzes
        assignments={assignments}
        assessments={assessments}
        isLoading={isLoading}
        error={errors.assignments || errors.assessments}
      />

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <AIAssistant onSendMessage={handleSendChatMessage} />
        </div>

        <div className="space-y-6">
          <RecentActivity
            activities={recentActivity}
            isLoading={isLoading}
            error={errors.activity}
          />

          <MentorSupport
            mentor={mentor}
            isLoading={isLoading}
            error={errors.mentor}
          />
        </div>
      </div>
    </div>
  );
}
