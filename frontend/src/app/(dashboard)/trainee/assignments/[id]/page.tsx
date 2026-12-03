"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { useAuthStore } from "@/stores";
import { learningService, progressService } from "@/services/learningService";
import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
  Badge,
  Button,
  Skeleton,
} from "@/components/ui";
import {
  ArrowLeftIcon,
  CalendarIcon,
  ClipboardDocumentListIcon,
  DocumentTextIcon,
  CheckCircleIcon,
  PaperAirplaneIcon,
} from "@heroicons/react/24/outline";
import type { Assignment, UserSubmission, MyAssignmentSubmission } from "@/types/learning";

function formatDate(dateString: string | null): string {
  if (!dateString) return "No deadline";
  return new Date(dateString).toLocaleDateString("en-US", {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function getTimeRemaining(dateString: string | null): string {
  if (!dateString) return "";
  const due = new Date(dateString);
  const now = new Date();
  const diff = due.getTime() - now.getTime();

  if (diff < 0) {
    const days = Math.abs(Math.floor(diff / (1000 * 60 * 60 * 24)));
    return `Overdue by ${days} day${days !== 1 ? "s" : ""}`;
  }

  const days = Math.floor(diff / (1000 * 60 * 60 * 24));
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));

  if (days > 0) return `${days} day${days !== 1 ? "s" : ""} remaining`;
  if (hours > 0) return `${hours} hour${hours !== 1 ? "s" : ""} remaining`;
  return "Due very soon";
}

export default function AssignmentDetailPage() {
  const params = useParams();
  const router = useRouter();
  const { user } = useAuthStore();
  const [assignment, setAssignment] = useState<Assignment | null>(null);
  const [submission, setSubmission] = useState<UserSubmission | null>(null);
  const [submissionHistory, setSubmissionHistory] = useState<MyAssignmentSubmission | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submissionText, setSubmissionText] = useState("");

  const assignmentId = Number(params.id);

  useEffect(() => {
    if (!assignmentId || isNaN(assignmentId)) {
      setError("Invalid assignment ID");
      setIsLoading(false);
      return;
    }

    const loadAssignment = async () => {
      setIsLoading(true);
      setError(null);
      try {
        const [data, history] = await Promise.all([
          learningService.getAssignment(assignmentId),
          progressService.getMyAssignmentSubmission(assignmentId).catch(() => null),
        ]);
        setAssignment(data);
        setSubmissionHistory(history);
      } catch (err) {
        setError("Failed to load assignment details");
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };

    loadAssignment();
  }, [assignmentId]);

  const handleSubmit = async () => {
    if (!user || !assignment || !submissionText.trim()) return;

    setIsSubmitting(true);
    setError(null);
    try {
      const result = await learningService.submitAssignment(assignment.id, {
        user_id: user.id,
        submission_text: submissionText,
      });
      setSubmission(result);
      setSubmissionText("");
      const history = await progressService.getMyAssignmentSubmission(assignment.id).catch(() => null);
      setSubmissionHistory(history);
    } catch (err) {
      setError("Failed to submit assignment. Please try again.");
      console.error(err);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!user) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <p className="text-secondary-600">Please log in to view this content.</p>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-48 w-full" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  if (error || !assignment) {
    return (
      <div className="space-y-4">
        <Button variant="ghost" onClick={() => router.back()}>
          <ArrowLeftIcon className="mr-2 h-4 w-4" />
          Back
        </Button>
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
          {error || "Assignment not found"}
        </div>
      </div>
    );
  }

  const isOverdue = assignment.due_date && new Date(assignment.due_date) < new Date();
  const hasSubmitted = submissionHistory?.is_submitted || submission !== null;

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => router.back()}>
          <ArrowLeftIcon className="mr-2 h-4 w-4" />
          Back
        </Button>
      </div>

      {/* Assignment Header */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-4">
            <div className="flex-1">
              <div className="flex items-center gap-2 mb-2">
                <ClipboardDocumentListIcon className="h-6 w-6 text-primary-600" />
                {isOverdue && !hasSubmitted && (
                  <Badge variant="error">Overdue</Badge>
                )}
                {hasSubmitted && (
                  <Badge variant="success">Submitted</Badge>
                )}
              </div>
              <h1 className="text-2xl font-bold text-secondary-900 mb-2">
                {assignment.title}
              </h1>
              <p className="text-secondary-600 mb-4">{assignment.description}</p>
              <div className="flex flex-wrap items-center gap-4 text-sm text-secondary-500">
                <span className="flex items-center gap-1">
                  <CalendarIcon className="h-4 w-4" />
                  Due: {formatDate(assignment.due_date)}
                </span>
                {assignment.due_date && (
                  <span className={isOverdue ? "text-red-600 font-medium" : "text-primary-600"}>
                    {getTimeRemaining(assignment.due_date)}
                  </span>
                )}
              </div>
            </div>
            <div className="flex flex-col items-end gap-2">
              <div className="text-right">
                <p className="text-sm text-secondary-500">Max Score</p>
                <p className="text-2xl font-bold text-primary-600">
                  {assignment.max_score} pts
                </p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Instructions */}
      {assignment.instructions && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <DocumentTextIcon className="h-5 w-5" />
              Instructions
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="prose prose-secondary max-w-none">
              <p className="whitespace-pre-wrap">{assignment.instructions}</p>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Submission Section */}
      {hasSubmitted ? (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-green-600">
              <CheckCircleIcon className="h-5 w-5" />
              Your Submission
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="rounded-lg bg-secondary-50 p-4">
                <p className="text-sm text-secondary-500 mb-2">Submitted on:</p>
                <p className="text-secondary-700">
                  {formatDate(submissionHistory?.submitted_at || submission?.submitted_at || null)}
                </p>
              </div>
              <div className="rounded-lg bg-secondary-50 p-4">
                <p className="text-sm text-secondary-500 mb-2">Your answer:</p>
                <p className="text-secondary-700 whitespace-pre-wrap">
                  {submissionHistory?.submissions?.[0]?.submission_text || submission?.submission_text}
                </p>
              </div>
              {(submissionHistory?.is_graded || submission?.is_graded) && (
                <div className="rounded-lg bg-green-50 border border-green-200 p-4">
                  <div className="flex items-center justify-between mb-2">
                    <p className="text-sm font-medium text-green-800">Grade</p>
                    <p className="text-xl font-bold text-green-700">
                      {submissionHistory?.score ?? submission?.score} / {submissionHistory?.max_score ?? submission?.max_score}
                    </p>
                  </div>
                  {(submissionHistory?.feedback || submission?.feedback) && (
                    <div className="mt-3 pt-3 border-t border-green-200">
                      <p className="text-sm text-secondary-500 mb-1">Feedback:</p>
                      <p className="text-secondary-700">{submissionHistory?.feedback || submission?.feedback}</p>
                    </div>
                  )}
                </div>
              )}
              {!(submissionHistory?.is_graded || submission?.is_graded) && (
                <div className="rounded-lg bg-yellow-50 border border-yellow-200 p-4 text-yellow-800">
                  Your submission is pending review. You will be notified once it&apos;s graded.
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <PaperAirplaneIcon className="h-5 w-5" />
              Submit Your Work
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {isOverdue && (
                <div className="rounded-lg bg-red-50 border border-red-200 p-4 text-red-700">
                  This assignment is past due. Late submissions may not be accepted or may receive a penalty.
                </div>
              )}
              <div>
                <label
                  htmlFor="submission"
                  className="block text-sm font-medium text-secondary-700 mb-2"
                >
                  Your Answer
                </label>
                <textarea
                  id="submission"
                  value={submissionText}
                  onChange={(e) => setSubmissionText(e.target.value)}
                  rows={8}
                  className="w-full rounded-lg border border-secondary-300 px-4 py-3 text-secondary-900 placeholder-secondary-400 focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
                  placeholder="Enter your answer here..."
                />
              </div>
              <div className="flex items-center justify-between">
                <p className="text-sm text-secondary-500">
                  {submissionText.length > 0
                    ? `${submissionText.length} characters`
                    : "Write your answer above"}
                </p>
                <Button
                  variant="primary"
                  onClick={handleSubmit}
                  disabled={isSubmitting || !submissionText.trim()}
                >
                  {isSubmitting ? (
                    "Submitting..."
                  ) : (
                    <>
                      <PaperAirplaneIcon className="mr-2 h-4 w-4" />
                      Submit Assignment
                    </>
                  )}
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Submission History */}
      {submissionHistory && submissionHistory.submissions && submissionHistory.submissions.length > 1 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <ClipboardDocumentListIcon className="h-5 w-5" />
              Submission History ({submissionHistory.submission_count} total)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {submissionHistory.submissions.slice(1).map((sub, index) => (
                <div
                  key={sub.id || index}
                  className="rounded-lg border border-secondary-200 p-4"
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm text-secondary-500">
                      Submitted: {formatDate(sub.submitted_at)}
                    </span>
                    <Badge variant="default">Previous Submission</Badge>
                  </div>
                  <p className="text-secondary-700 text-sm line-clamp-2">
                    {sub.submission_text}
                  </p>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
