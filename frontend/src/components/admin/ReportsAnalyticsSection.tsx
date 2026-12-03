"use client";

import { Card, CardHeader, CardTitle, CardContent, Button, Skeleton } from "@/components/ui";
import { ChartBarIcon, ArrowTrendingUpIcon } from "@heroicons/react/24/outline";
import Link from "next/link";
import { ROUTES } from "@/lib/constants";
import type { AnalyticsOverview } from "@/types/admin";

interface ReportsAnalyticsSectionProps {
  analytics: AnalyticsOverview;
  isLoading: boolean;
}

export function ReportsAnalyticsSection({
  analytics,
  isLoading,
}: ReportsAnalyticsSectionProps) {
  if (isLoading) {
    return (
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <ChartBarIcon className="h-5 w-5" />
            Reports & Analytics
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {[1, 2, 3, 4].map((i) => (
              <Skeleton key={i} className="h-40 w-full rounded-lg" />
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  const { learning_progress, assessment_performance, user_engagement, mentor_activity } = analytics;

  const hasNoData =
    learning_progress.total_enrollments === 0 &&
    assessment_performance.total_assessments_taken === 0 &&
    user_engagement.daily_active_users === 0;

  return (
    <Card className="mb-8">
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <ChartBarIcon className="h-5 w-5" />
          Reports & Analytics
        </CardTitle>
        <Link href={ROUTES.ADMIN.ANALYTICS}>
          <Button variant="outline" size="sm">View Full Analytics</Button>
        </Link>
      </CardHeader>
      <CardContent>
        {hasNoData && (
          <div className="mb-4 rounded-lg border border-yellow-200 bg-yellow-50 p-3 text-sm text-yellow-700">
            Analytics API is pending implementation. Data shown reflects current available metrics.
          </div>
        )}

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <div className="rounded-lg border border-secondary-200 p-4">
            <div className="flex items-center gap-2 mb-3">
              <ArrowTrendingUpIcon className="h-5 w-5 text-blue-600" />
              <h3 className="font-medium text-secondary-900">Learning Progress</h3>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {learning_progress.total_enrollments}
                </p>
                <p className="text-xs text-secondary-500">Total Enrollments</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {learning_progress.completed_paths}
                </p>
                <p className="text-xs text-secondary-500">Completed Paths</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {learning_progress.in_progress_paths}
                </p>
                <p className="text-xs text-secondary-500">In Progress</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-green-600">
                  {learning_progress.completion_rate}%
                </p>
                <p className="text-xs text-secondary-500">Completion Rate</p>
              </div>
            </div>
          </div>

          <div className="rounded-lg border border-secondary-200 p-4">
            <div className="flex items-center gap-2 mb-3">
              <ChartBarIcon className="h-5 w-5 text-green-600" />
              <h3 className="font-medium text-secondary-900">Assessment Performance</h3>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {assessment_performance.total_assessments_taken}
                </p>
                <p className="text-xs text-secondary-500">Assessments Taken</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {assessment_performance.average_score}%
                </p>
                <p className="text-xs text-secondary-500">Average Score</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-green-600">
                  {assessment_performance.pass_rate}%
                </p>
                <p className="text-xs text-secondary-500">Pass Rate</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {assessment_performance.top_performing_courses.length}
                </p>
                <p className="text-xs text-secondary-500">Top Courses</p>
              </div>
            </div>
          </div>

          <div className="rounded-lg border border-secondary-200 p-4">
            <div className="flex items-center gap-2 mb-3">
              <ChartBarIcon className="h-5 w-5 text-purple-600" />
              <h3 className="font-medium text-secondary-900">User Engagement</h3>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {user_engagement.daily_active_users}
                </p>
                <p className="text-xs text-secondary-500">Daily Active</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {user_engagement.weekly_active_users}
                </p>
                <p className="text-xs text-secondary-500">Weekly Active</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {user_engagement.monthly_active_users}
                </p>
                <p className="text-xs text-secondary-500">Monthly Active</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {user_engagement.total_chat_sessions}
                </p>
                <p className="text-xs text-secondary-500">Chat Sessions</p>
              </div>
            </div>
          </div>

          <div className="rounded-lg border border-secondary-200 p-4">
            <div className="flex items-center gap-2 mb-3">
              <ChartBarIcon className="h-5 w-5 text-orange-600" />
              <h3 className="font-medium text-secondary-900">Mentor Activity</h3>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {mentor_activity.active_mentors}
                </p>
                <p className="text-xs text-secondary-500">Active Mentors</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {mentor_activity.total_feedback_given}
                </p>
                <p className="text-xs text-secondary-500">Feedback Given</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {mentor_activity.assignments_reviewed}
                </p>
                <p className="text-xs text-secondary-500">Reviews Done</p>
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {mentor_activity.average_response_time_hours}h
                </p>
                <p className="text-xs text-secondary-500">Avg Response</p>
              </div>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
