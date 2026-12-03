"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { useAuthStore } from "@/stores";
import { learningService, enrollmentService } from "@/services/learningService";
import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
  Badge,
  Button,
  Progress,
  Skeleton,
} from "@/components/ui";
import { ROUTES } from "@/lib/constants";
import {
  BookOpenIcon,
  AcademicCapIcon,
  ClockIcon,
  ArrowRightIcon,
  PlusIcon,
} from "@heroicons/react/24/outline";
import type { LearningPath, LearningPathEnrollmentWithDetails } from "@/types/learning";

export default function MyLearningPage() {
  const { user } = useAuthStore();
  const [allPaths, setAllPaths] = useState<LearningPath[]>([]);
  const [enrolledPaths, setEnrolledPaths] = useState<LearningPathEnrollmentWithDetails[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user) return;

    const loadData = async () => {
      setIsLoading(true);
      setError(null);
      try {
        // Load all available paths and user's enrolled paths in parallel
        const [paths, enrollments] = await Promise.all([
          learningService.getLearningPaths(user.tenant_id),
          enrollmentService.getMyLearningPathEnrollments(),
        ]);
        setAllPaths(paths);
        setEnrolledPaths(enrollments);
      } catch (err) {
        setError("Failed to load learning paths");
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
        <p className="text-secondary-600">Please log in to view your learning.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-secondary-900">My Learning</h1>
          <p className="mt-1 text-secondary-600">
            Track your progress and continue learning
          </p>
        </div>
        <Link href={ROUTES.TRAINEE.COURSES}>
          <Button variant="primary">
            <PlusIcon className="mr-2 h-4 w-4" />
            Browse Courses
          </Button>
        </Link>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
          {error}
        </div>
      )}

      {/* Enrolled Learning Paths Section */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <AcademicCapIcon className="h-5 w-5" />
            Enrolled Learning Paths
          </CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="space-y-4">
              {[1, 2, 3].map((i) => (
                <Skeleton key={i} className="h-24 w-full" />
              ))}
            </div>
          ) : enrolledPaths.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-12 text-center">
              <div className="rounded-full bg-secondary-100 p-4 mb-4">
                <BookOpenIcon className="h-8 w-8 text-secondary-400" />
              </div>
              <h3 className="text-lg font-medium text-secondary-900 mb-2">
                No enrolled courses yet
              </h3>
              <p className="text-secondary-600 mb-4 max-w-md">
                Start your learning journey by browsing available learning paths
                and enrolling in courses that match your goals.
              </p>
              <Link href={ROUTES.TRAINEE.COURSES}>
                <Button variant="primary">
                  Browse Learning Paths
                  <ArrowRightIcon className="ml-2 h-4 w-4" />
                </Button>
              </Link>
            </div>
          ) : (
            <div className="space-y-4">
              {enrolledPaths.map((enrollment) => (
                <div
                  key={enrollment.id}
                  className="flex items-center justify-between rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors"
                >
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <h3 className="font-medium text-secondary-900 truncate">
                        {enrollment.learning_path_title}
                      </h3>
                      <Badge
                        variant={
                          enrollment.difficulty_level === "beginner"
                            ? "success"
                            : enrollment.difficulty_level === "intermediate"
                            ? "warning"
                            : "error"
                        }
                      >
                        {enrollment.difficulty_level}
                      </Badge>
                      <Badge
                        variant={
                          enrollment.status === "completed"
                            ? "success"
                            : enrollment.status === "enrolled"
                            ? "info"
                            : "default"
                        }
                      >
                        {enrollment.status}
                      </Badge>
                    </div>
                    <p className="text-sm text-secondary-500 mt-1 line-clamp-1">
                      {enrollment.learning_path_description}
                    </p>
                    <div className="mt-3 flex items-center gap-4">
                      <Progress
                        value={enrollment.progress_percentage}
                        size="sm"
                        className="max-w-xs"
                      />
                      <span className="text-sm font-medium text-secondary-700">
                        {enrollment.progress_percentage}%
                      </span>
                    </div>
                    <p className="text-xs text-secondary-400 mt-2">
                      {enrollment.courses_completed} of {enrollment.course_count} courses completed
                    </p>
                  </div>
                  <div className="ml-4 flex items-center gap-2">
                    <Link href={`${ROUTES.TRAINEE.LEARNING_PATHS}/${enrollment.learning_path_id}`}>
                      <Button variant="outline" size="sm">
                        {enrollment.progress_percentage === 100 ? "Review" : "Continue"}
                        <ArrowRightIcon className="ml-1 h-4 w-4" />
                      </Button>
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Available Learning Paths Section */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BookOpenIcon className="h-5 w-5" />
            Available Learning Paths
          </CardTitle>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              {[1, 2, 3].map((i) => (
                <Skeleton key={i} className="h-48 w-full" />
              ))}
            </div>
          ) : allPaths.length === 0 ? (
            <p className="text-center text-secondary-600 py-8">
              No learning paths available at this time.
            </p>
          ) : (
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              {allPaths
                .filter(p => p.is_published && !enrolledPaths.some(e => e.learning_path_id === p.id))
                .map((path) => (
                <div
                  key={path.id}
                  className="rounded-lg border border-secondary-200 p-4 hover:shadow-md transition-shadow"
                >
                  <div className="flex items-start justify-between mb-2">
                    <Badge
                      variant={
                        path.difficulty_level === "beginner"
                          ? "success"
                          : path.difficulty_level === "intermediate"
                          ? "warning"
                          : "error"
                      }
                    >
                      {path.difficulty_level}
                    </Badge>
                    <div className="flex items-center text-sm text-secondary-500">
                      <ClockIcon className="mr-1 h-4 w-4" />
                      {path.estimated_hours}h
                    </div>
                  </div>
                  <h3 className="font-medium text-secondary-900 mb-2">
                    {path.title}
                  </h3>
                  <p className="text-sm text-secondary-600 line-clamp-2 mb-4">
                    {path.description}
                  </p>
                  <Link href={`${ROUTES.TRAINEE.LEARNING_PATHS}/${path.id}`}>
                    <Button variant="outline" size="sm" className="w-full">
                      View Details
                    </Button>
                  </Link>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
