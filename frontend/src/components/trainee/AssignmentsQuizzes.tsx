"use client";

import Link from "next/link";
import { Card, CardHeader, CardTitle, CardContent, Badge, Button, SkeletonList } from "@/components/ui";
import { ClipboardDocumentCheckIcon, ArrowRightIcon, CalendarIcon } from "@heroicons/react/24/outline";
import type { Assignment, Assessment } from "@/types/learning";
import { ROUTES } from "@/lib/constants";

interface AssignmentsQuizzesProps {
  assignments: Assignment[];
  assessments: Assessment[];
  isLoading: boolean;
  error?: string | null;
}

function formatDueDate(dateString: string | null): string {
  if (!dateString) return "No deadline";
  const date = new Date(dateString);
  const now = new Date();
  const diffDays = Math.ceil((date.getTime() - now.getTime()) / (1000 * 60 * 60 * 24));

  if (diffDays < 0) return "Overdue";
  if (diffDays === 0) return "Due today";
  if (diffDays === 1) return "Due tomorrow";
  if (diffDays <= 7) return `Due in ${diffDays} days`;
  return date.toLocaleDateString();
}

function getDueBadgeVariant(dateString: string | null): "default" | "warning" | "error" {
  if (!dateString) return "default";
  const date = new Date(dateString);
  const now = new Date();
  const diffDays = Math.ceil((date.getTime() - now.getTime()) / (1000 * 60 * 60 * 24));

  if (diffDays < 0) return "error";
  if (diffDays <= 3) return "warning";
  return "default";
}

export function AssignmentsQuizzes({
  assignments,
  assessments,
  isLoading,
  error,
}: AssignmentsQuizzesProps) {
  const hasItems = assignments.length > 0 || assessments.length > 0;

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <ClipboardDocumentCheckIcon className="h-5 w-5" />
          Assignments & Quizzes
        </CardTitle>
        <div className="flex gap-2">
          <Link href={ROUTES.TRAINEE.ASSIGNMENTS}>
            <Button variant="ghost" size="sm">
              Assignments
              <ArrowRightIcon className="ml-1 h-4 w-4" />
            </Button>
          </Link>
          <Link href={ROUTES.TRAINEE.ASSESSMENTS}>
            <Button variant="ghost" size="sm">
              Assessments
              <ArrowRightIcon className="ml-1 h-4 w-4" />
            </Button>
          </Link>
        </div>
      </CardHeader>
      <CardContent>
        {isLoading && <SkeletonList count={4} />}

        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700 text-sm">
            {error}
          </div>
        )}

        {!isLoading && !error && !hasItems && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-3 mb-3">
              <ClipboardDocumentCheckIcon className="h-6 w-6 text-secondary-400" />
            </div>
            <p className="text-secondary-600">No pending assignments or quizzes</p>
            <p className="text-sm text-secondary-500 mt-1">
              You&apos;re all caught up!
            </p>
          </div>
        )}

        {!isLoading && !error && hasItems && (
          <div className="space-y-3">
            {assignments.slice(0, 2).map((assignment) => (
              <div
                key={`assignment-${assignment.id}`}
                className="flex items-center justify-between rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors"
              >
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <Badge variant="info">Assignment</Badge>
                    <h3 className="font-medium text-secondary-900 truncate">{assignment.title}</h3>
                  </div>
                  <p className="text-sm text-secondary-500 mt-1 flex items-center">
                    <CalendarIcon className="mr-1 h-4 w-4" />
                    {formatDueDate(assignment.due_date)}
                  </p>
                </div>
                <div className="ml-4 flex items-center gap-2">
                  <Badge variant={getDueBadgeVariant(assignment.due_date)}>
                    {assignment.max_score} pts
                  </Badge>
                  <Link href={`${ROUTES.TRAINEE.ASSIGNMENTS}/${assignment.id}`}>
                    <Button variant="outline" size="sm">
                      View
                    </Button>
                  </Link>
                </div>
              </div>
            ))}

            {assessments.slice(0, 2).map((assessment) => (
              <div
                key={`assessment-${assessment.id}`}
                className="flex items-center justify-between rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors"
              >
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <Badge variant="warning">Quiz</Badge>
                    <h3 className="font-medium text-secondary-900 truncate">{assessment.title}</h3>
                  </div>
                  <p className="text-sm text-secondary-500 mt-1">
                    {assessment.time_limit_minutes} min • Pass: {assessment.passing_score}%
                  </p>
                </div>
                <div className="ml-4 flex items-center gap-2">
                  <Badge variant="default">
                    {assessment.max_attempts} attempts
                  </Badge>
                  <Link href={`${ROUTES.TRAINEE.ASSESSMENTS}/${assessment.id}`}>
                    <Button variant="primary" size="sm">
                      Start
                    </Button>
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
