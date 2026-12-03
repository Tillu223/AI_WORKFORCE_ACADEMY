"use client";

import { useEffect, useState } from "react";
import { ProtectedRoute } from "@/components/auth";
import { ROLES } from "@/lib/constants";
import { useAuthStore } from "@/stores";
import { adminService } from "@/services/adminService";
import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
  Button,
  Skeleton,
} from "@/components/ui";
import {
  ChartBarIcon,
  ArrowTrendingUpIcon,
  UserGroupIcon,
  AcademicCapIcon,
  ClockIcon,
  ArrowPathIcon,
} from "@heroicons/react/24/outline";
import type { AnalyticsOverview } from "@/types/admin";

const defaultAnalytics: AnalyticsOverview = {
  learning_progress: {
    total_enrollments: 0,
    completed_paths: 0,
    in_progress_paths: 0,
    average_progress_percentage: 0,
    completion_rate: 0,
  },
  assessment_performance: {
    total_assessments_taken: 0,
    average_score: 0,
    pass_rate: 0,
    top_performing_courses: [],
  },
  user_engagement: {
    daily_active_users: 0,
    weekly_active_users: 0,
    monthly_active_users: 0,
    average_session_duration_minutes: 0,
    total_chat_sessions: 0,
  },
  mentor_activity: {
    active_mentors: 0,
    total_feedback_given: 0,
    assignments_reviewed: 0,
    average_response_time_hours: 0,
  },
};

export default function AdminAnalyticsPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id;

  const [isLoading, setIsLoading] = useState(true);
  const [analytics, setAnalytics] = useState<AnalyticsOverview>(defaultAnalytics);

  useEffect(() => {
    async function fetchData() {
      if (!tenantId) {
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      try {
        const data = await adminService.getAnalytics(tenantId);
        setAnalytics(data);
      } catch (error) {
        console.error("Failed to fetch analytics:", error);
      } finally {
        setIsLoading(false);
      }
    }

    fetchData();
  }, [tenantId]);

  const handleRefresh = async () => {
    if (!tenantId) return;
    setIsLoading(true);
    try {
      const data = await adminService.getAnalytics(tenantId);
      setAnalytics(data);
    } catch (error) {
      console.error("Failed to refresh analytics:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const { learning_progress, assessment_performance, user_engagement, mentor_activity } = analytics;

  const hasNoData =
    learning_progress.total_enrollments === 0 &&
    assessment_performance.total_assessments_taken === 0 &&
    user_engagement.daily_active_users === 0;

  return (
    <ProtectedRoute allowedRoles={[ROLES.ADMIN]}>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-secondary-900">Reports & Analytics</h1>
            <p className="text-secondary-600">
              View detailed analytics and performance metrics.
            </p>
          </div>
          <Button variant="outline" size="sm" onClick={handleRefresh} disabled={isLoading}>
            <ArrowPathIcon className={`mr-1 h-4 w-4 ${isLoading ? "animate-spin" : ""}`} />
            Refresh
          </Button>
        </div>

        {hasNoData && !isLoading && (
          <div className="rounded-lg border border-yellow-200 bg-yellow-50 p-4 text-sm text-yellow-700">
            Analytics API is pending implementation. Data shown reflects current available metrics.
            See docs/MISSING_APIS_PHASE_7_5.md for details.
          </div>
        )}

        {isLoading ? (
          <div className="grid gap-6 md:grid-cols-2">
            {[1, 2, 3, 4].map((i) => (
              <Card key={i}>
                <CardHeader>
                  <Skeleton className="h-6 w-48" />
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 gap-4">
                    {[1, 2, 3, 4].map((j) => (
                      <Skeleton key={j} className="h-20 w-full" />
                    ))}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        ) : (
          <div className="grid gap-6 md:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <ArrowTrendingUpIcon className="h-5 w-5 text-blue-600" />
                  Learning Progress
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-4">
                  <div className="rounded-lg bg-blue-50 p-4 text-center">
                    <p className="text-3xl font-bold text-blue-700">
                      {learning_progress.total_enrollments}
                    </p>
                    <p className="text-sm text-blue-600">Total Enrollments</p>
                  </div>
                  <div className="rounded-lg bg-green-50 p-4 text-center">
                    <p className="text-3xl font-bold text-green-700">
                      {learning_progress.completed_paths}
                    </p>
                    <p className="text-sm text-green-600">Completed Paths</p>
                  </div>
                  <div className="rounded-lg bg-yellow-50 p-4 text-center">
                    <p className="text-3xl font-bold text-yellow-700">
                      {learning_progress.in_progress_paths}
                    </p>
                    <p className="text-sm text-yellow-600">In Progress</p>
                  </div>
                  <div className="rounded-lg bg-purple-50 p-4 text-center">
                    <p className="text-3xl font-bold text-purple-700">
                      {learning_progress.completion_rate}%
                    </p>
                    <p className="text-sm text-purple-600">Completion Rate</p>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <AcademicCapIcon className="h-5 w-5 text-green-600" />
                  Assessment Performance
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-4">
                  <div className="rounded-lg bg-blue-50 p-4 text-center">
                    <p className="text-3xl font-bold text-blue-700">
                      {assessment_performance.total_assessments_taken}
                    </p>
                    <p className="text-sm text-blue-600">Assessments Taken</p>
                  </div>
                  <div className="rounded-lg bg-green-50 p-4 text-center">
                    <p className="text-3xl font-bold text-green-700">
                      {assessment_performance.average_score}%
                    </p>
                    <p className="text-sm text-green-600">Average Score</p>
                  </div>
                  <div className="rounded-lg bg-purple-50 p-4 text-center">
                    <p className="text-3xl font-bold text-purple-700">
                      {assessment_performance.pass_rate}%
                    </p>
                    <p className="text-sm text-purple-600">Pass Rate</p>
                  </div>
                  <div className="rounded-lg bg-orange-50 p-4 text-center">
                    <p className="text-3xl font-bold text-orange-700">
                      {assessment_performance.top_performing_courses.length}
                    </p>
                    <p className="text-sm text-orange-600">Top Courses</p>
                  </div>
                </div>
                {assessment_performance.top_performing_courses.length > 0 && (
                  <div className="mt-4">
                    <h4 className="text-sm font-medium text-secondary-700 mb-2">
                      Top Performing Courses
                    </h4>
                    <div className="space-y-2">
                      {assessment_performance.top_performing_courses.map((course) => (
                        <div
                          key={course.course_id}
                          className="flex items-center justify-between rounded-lg bg-secondary-50 p-2 text-sm"
                        >
                          <span className="text-secondary-700">{course.course_title}</span>
                          <span className="font-medium text-green-600">
                            {course.average_score}%
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <UserGroupIcon className="h-5 w-5 text-purple-600" />
                  User Engagement
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-4">
                  <div className="rounded-lg bg-blue-50 p-4 text-center">
                    <p className="text-3xl font-bold text-blue-700">
                      {user_engagement.daily_active_users}
                    </p>
                    <p className="text-sm text-blue-600">Daily Active</p>
                  </div>
                  <div className="rounded-lg bg-green-50 p-4 text-center">
                    <p className="text-3xl font-bold text-green-700">
                      {user_engagement.weekly_active_users}
                    </p>
                    <p className="text-sm text-green-600">Weekly Active</p>
                  </div>
                  <div className="rounded-lg bg-purple-50 p-4 text-center">
                    <p className="text-3xl font-bold text-purple-700">
                      {user_engagement.monthly_active_users}
                    </p>
                    <p className="text-sm text-purple-600">Monthly Active</p>
                  </div>
                  <div className="rounded-lg bg-orange-50 p-4 text-center">
                    <p className="text-3xl font-bold text-orange-700">
                      {user_engagement.total_chat_sessions}
                    </p>
                    <p className="text-sm text-orange-600">Chat Sessions</p>
                  </div>
                </div>
                <div className="mt-4 rounded-lg border border-secondary-200 p-3">
                  <div className="flex items-center gap-2">
                    <ClockIcon className="h-4 w-4 text-secondary-500" />
                    <span className="text-sm text-secondary-600">
                      Average Session Duration:
                    </span>
                    <span className="font-medium text-secondary-900">
                      {user_engagement.average_session_duration_minutes} minutes
                    </span>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <ChartBarIcon className="h-5 w-5 text-orange-600" />
                  Mentor Activity
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-4">
                  <div className="rounded-lg bg-blue-50 p-4 text-center">
                    <p className="text-3xl font-bold text-blue-700">
                      {mentor_activity.active_mentors}
                    </p>
                    <p className="text-sm text-blue-600">Active Mentors</p>
                  </div>
                  <div className="rounded-lg bg-green-50 p-4 text-center">
                    <p className="text-3xl font-bold text-green-700">
                      {mentor_activity.total_feedback_given}
                    </p>
                    <p className="text-sm text-green-600">Feedback Given</p>
                  </div>
                  <div className="rounded-lg bg-purple-50 p-4 text-center">
                    <p className="text-3xl font-bold text-purple-700">
                      {mentor_activity.assignments_reviewed}
                    </p>
                    <p className="text-sm text-purple-600">Reviews Done</p>
                  </div>
                  <div className="rounded-lg bg-orange-50 p-4 text-center">
                    <p className="text-3xl font-bold text-orange-700">
                      {mentor_activity.average_response_time_hours}h
                    </p>
                    <p className="text-sm text-orange-600">Avg Response</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </ProtectedRoute>
  );
}
