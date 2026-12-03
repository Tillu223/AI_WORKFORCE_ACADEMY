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
  ClipboardDocumentCheckIcon,
  ClockIcon,
  ArrowRightIcon,
  AcademicCapIcon,
  CheckCircleIcon,
} from "@heroicons/react/24/outline";
import type { Assessment, Course } from "@/types/learning";

interface AssessmentWithCourse extends Assessment {
  course?: Course;
}

export default function AssessmentsPage() {
  const { user } = useAuthStore();
  const [assessments, setAssessments] = useState<AssessmentWithCourse[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user) return;

    const loadData = async () => {
      setIsLoading(true);
      setError(null);
      try {
        const coursesData = await learningService.getCourses(user.tenant_id);
        setCourses(coursesData.filter(c => c.is_published));

        const allAssessments: AssessmentWithCourse[] = [];
        for (const course of coursesData.filter(c => c.is_published)) {
          try {
            const courseAssessments = await learningService.getAssessments(course.id);
            const publishedAssessments = courseAssessments
              .filter(a => a.is_published)
              .map(a => ({ ...a, course }));
            allAssessments.push(...publishedAssessments);
          } catch {
            // Skip courses that fail to load assessments
          }
        }
        setAssessments(allAssessments);
      } catch (err) {
        setError("Failed to load assessments");
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };

    loadData();
  }, [user]);

  if (!user) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <p className="text-secondary-600">Please log in to view assessments.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-secondary-900">
          Quizzes & Assessments
        </h1>
        <p className="mt-1 text-secondary-600">
          Test your knowledge with quizzes and assessments from your courses
        </p>
      </div>

      {/* Stats */}
      <div className="grid gap-4 sm:grid-cols-3">
        <Card>
          <CardContent className="pt-4 pb-4">
            <div className="flex items-center gap-3">
              <div className="rounded-full bg-blue-100 p-2">
                <ClipboardDocumentCheckIcon className="h-5 w-5 text-blue-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {assessments.length}
                </p>
                <p className="text-sm text-secondary-500">Total Assessments</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-4 pb-4">
            <div className="flex items-center gap-3">
              <div className="rounded-full bg-green-100 p-2">
                <AcademicCapIcon className="h-5 w-5 text-green-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">
                  {courses.length}
                </p>
                <p className="text-sm text-secondary-500">Courses with Quizzes</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-4 pb-4">
            <div className="flex items-center gap-3">
              <div className="rounded-full bg-purple-100 p-2">
                <CheckCircleIcon className="h-5 w-5 text-purple-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-secondary-900">0</p>
                <p className="text-sm text-secondary-500">Completed</p>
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

      {/* Assessments List */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <ClipboardDocumentCheckIcon className="h-5 w-5" />
            All Assessments
          </CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="space-y-4">
              {[1, 2, 3, 4].map((i) => (
                <Skeleton key={i} className="h-24 w-full" />
              ))}
            </div>
          ) : assessments.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-12 text-center">
              <div className="rounded-full bg-secondary-100 p-4 mb-4">
                <ClipboardDocumentCheckIcon className="h-8 w-8 text-secondary-400" />
              </div>
              <h3 className="text-lg font-medium text-secondary-900 mb-2">
                No assessments available
              </h3>
              <p className="text-secondary-600 max-w-md">
                Assessments will appear here once you enroll in courses that have quizzes.
              </p>
              <Link href={ROUTES.TRAINEE.COURSES} className="mt-4">
                <Button variant="primary">
                  Browse Courses
                  <ArrowRightIcon className="ml-2 h-4 w-4" />
                </Button>
              </Link>
            </div>
          ) : (
            <div className="space-y-3">
              {assessments.map((assessment) => (
                <AssessmentCard key={assessment.id} assessment={assessment} />
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

interface AssessmentCardProps {
  assessment: AssessmentWithCourse;
}

function AssessmentCard({ assessment }: AssessmentCardProps) {
  return (
    <div className="flex items-center justify-between rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors">
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-2 mb-1">
          <h3 className="font-medium text-secondary-900 truncate">
            {assessment.title}
          </h3>
          <Badge variant="info">Quiz</Badge>
        </div>
        <p className="text-sm text-secondary-500 line-clamp-1">
          {assessment.description}
        </p>
        {assessment.course && (
          <p className="text-xs text-secondary-400 mt-1">
            From: {assessment.course.title}
          </p>
        )}
        <div className="flex items-center gap-4 mt-2 text-xs text-secondary-400">
          <span className="flex items-center gap-1">
            <ClockIcon className="h-3 w-3" />
            {assessment.time_limit_minutes} minutes
          </span>
          <span>Pass: {assessment.passing_score}%</span>
          {assessment.max_attempts && (
            <span>{assessment.max_attempts} attempts max</span>
          )}
        </div>
      </div>
      <div className="ml-4">
        <Link href={`${ROUTES.TRAINEE.ASSESSMENTS}/${assessment.id}`}>
          <Button variant="primary" size="sm">
            Start Quiz
            <ArrowRightIcon className="ml-1 h-4 w-4" />
          </Button>
        </Link>
      </div>
    </div>
  );
}
