"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useAuthStore } from "@/stores";
import { learningService } from "@/services/learningService";
import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
  Badge,
  Button,
  Skeleton,
} from "@/components/ui";
import { ROUTES } from "@/lib/constants";
import {
  ClipboardDocumentListIcon,
  CalendarIcon,
  ArrowRightIcon,
  ClockIcon,
  ExclamationCircleIcon,
} from "@heroicons/react/24/outline";
import type { Assignment } from "@/types/learning";


function getAssignmentStatus(assignment: Assignment): "pending" | "overdue" | "upcoming" {
  if (!assignment.due_date) return "pending";
  const dueDate = new Date(assignment.due_date);
  const now = new Date();
  if (dueDate < now) return "overdue";
  const daysUntilDue = Math.ceil((dueDate.getTime() - now.getTime()) / (1000 * 60 * 60 * 24));
  if (daysUntilDue <= 3) return "pending";
  return "upcoming";
}

function formatDueDate(dateString: string | null): string {
  if (!dateString) return "No deadline";
  const date = new Date(dateString);
  const now = new Date();
  const diffDays = Math.ceil((date.getTime() - now.getTime()) / (1000 * 60 * 60 * 24));

  if (diffDays < 0) return `Overdue by ${Math.abs(diffDays)} day${Math.abs(diffDays) !== 1 ? "s" : ""}`;
  if (diffDays === 0) return "Due today";
  if (diffDays === 1) return "Due tomorrow";
  if (diffDays <= 7) return `Due in ${diffDays} days`;
  return `Due ${date.toLocaleDateString()}`;
}

export default function AssignmentsPage() {
  const { user } = useAuthStore();
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user) return;

    const loadAssignments = async () => {
      setIsLoading(true);
      setError(null);
      try {
        const data = await learningService.getAssignments(user.tenant_id);
        setAssignments(data.filter(a => a.is_published));
      } catch (err) {
        setError("Failed to load assignments");
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };

    loadAssignments();
  }, [user]);

  const sortedAssignments = [...assignments].sort((a, b) => {
    if (!a.due_date && !b.due_date) return 0;
    if (!a.due_date) return 1;
    if (!b.due_date) return -1;
    return new Date(a.due_date).getTime() - new Date(b.due_date).getTime();
  });

  const overdueCount = assignments.filter(a => getAssignmentStatus(a) === "overdue").length;
  const pendingCount = assignments.filter(a => getAssignmentStatus(a) === "pending").length;

  if (!user) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <p className="text-secondary-600">Please log in to view assignments.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-secondary-900">Assignments</h1>
        <p className="mt-1 text-secondary-600">
          View and submit your course assignments
        </p>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 sm:grid-cols-3">
        <Card>
          <CardContent className="pt-4 pb-4">
            <div className="flex items-center gap-3">
              <div className="rounded-full bg-blue-100 p-2">
                <ClipboardDocumentListIcon className="h-5 w-5 text-blue-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {assignments.length}
                </p>
                <p className="text-sm text-secondary-500">Total Assignments</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-4 pb-4">
            <div className="flex items-center gap-3">
              <div className="rounded-full bg-yellow-100 p-2">
                <ClockIcon className="h-5 w-5 text-yellow-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {pendingCount}
                </p>
                <p className="text-sm text-secondary-500">Due Soon</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-4 pb-4">
            <div className="flex items-center gap-3">
              <div className="rounded-full bg-red-100 p-2">
                <ExclamationCircleIcon className="h-5 w-5 text-red-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {overdueCount}
                </p>
                <p className="text-sm text-secondary-500">Overdue</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
          {error}
        </div>
      )}

      {/* Assignments List */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <ClipboardDocumentListIcon className="h-5 w-5" />
            All Assignments
          </CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="space-y-4">
              {[1, 2, 3, 4].map((i) => (
                <Skeleton key={i} className="h-24 w-full" />
              ))}
            </div>
          ) : sortedAssignments.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-12 text-center">
              <div className="rounded-full bg-secondary-100 p-4 mb-4">
                <ClipboardDocumentListIcon className="h-8 w-8 text-secondary-400" />
              </div>
              <h3 className="text-lg font-medium text-secondary-900 mb-2">
                No assignments yet
              </h3>
              <p className="text-secondary-600">
                You don&apos;t have any assignments at this time.
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {sortedAssignments.map((assignment) => (
                <AssignmentCard key={assignment.id} assignment={assignment} />
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

interface AssignmentCardProps {
  assignment: Assignment;
}

function AssignmentCard({ assignment }: AssignmentCardProps) {
  const status = getAssignmentStatus(assignment);

  return (
    <div className="flex items-center justify-between rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors">
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-2 mb-1">
          <h3 className="font-medium text-secondary-900 truncate">
            {assignment.title}
          </h3>
          <Badge
            variant={
              status === "overdue"
                ? "error"
                : status === "pending"
                ? "warning"
                : "default"
            }
          >
            {status === "overdue" ? "Overdue" : status === "pending" ? "Due Soon" : "Upcoming"}
          </Badge>
        </div>
        <p className="text-sm text-secondary-500 line-clamp-1">
          {assignment.description}
        </p>
        <div className="flex items-center gap-4 mt-2 text-xs text-secondary-400">
          <span className="flex items-center gap-1">
            <CalendarIcon className="h-3 w-3" />
            {formatDueDate(assignment.due_date)}
          </span>
          <span>Max Score: {assignment.max_score} pts</span>
        </div>
      </div>
      <div className="ml-4">
        <Link href={`${ROUTES.TRAINEE.ASSIGNMENTS}/${assignment.id}`}>
          <Button variant="outline" size="sm">
            View
            <ArrowRightIcon className="ml-1 h-4 w-4" />
          </Button>
        </Link>
      </div>
    </div>
  );
}
