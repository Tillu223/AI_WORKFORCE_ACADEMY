"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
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
  Skeleton,
} from "@/components/ui";
import { ROUTES } from "@/lib/constants";
import {
  ArrowLeftIcon,
  BookOpenIcon,
  ClockIcon,
  AcademicCapIcon,
  CheckCircleIcon,
  PlayIcon,
} from "@heroicons/react/24/outline";
import type { LearningPathWithCourses, Course } from "@/types/learning";

export default function LearningPathDetailPage() {
  const params = useParams();
  const router = useRouter();
  const { user } = useAuthStore();
  const [path, setPath] = useState<LearningPathWithCourses | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isEnrolling, setIsEnrolling] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isEnrolled, setIsEnrolled] = useState(false);

  const pathId = Number(params.id);

  useEffect(() => {
    if (!pathId || isNaN(pathId)) {
      setError("Invalid learning path ID");
      setIsLoading(false);
      return;
    }

    const loadPath = async () => {
      setIsLoading(true);
      setError(null);
      try {
        // Load path data and check enrollment status in parallel
        const [pathData, enrollmentCheck] = await Promise.all([
          learningService.getLearningPath(pathId),
          enrollmentService.checkLearningPathEnrollment(pathId).catch(() => ({ enrolled: false })),
        ]);
        setPath(pathData);
        setIsEnrolled(enrollmentCheck.enrolled);
      } catch (err) {
        setError("Failed to load learning path details");
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };

    loadPath();
  }, [pathId]);

  const handleEnroll = async () => {
    if (!user || !path) return;

    setIsEnrolling(true);
    try {
      // Security: User ID is derived from JWT token, not passed from client
      await enrollmentService.enrollInLearningPath(path.id);
      setIsEnrolled(true);
    } catch (err) {
      setError("Failed to enroll in learning path");
      console.error(err);
    } finally {
      setIsEnrolling(false);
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
        <Skeleton className="h-64 w-full" />
        <div className="grid gap-4">
          {[1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-24 w-full" />
          ))}
        </div>
      </div>
    );
  }

  if (error || !path) {
    return (
      <div className="space-y-4">
        <Button variant="ghost" onClick={() => router.back()}>
          <ArrowLeftIcon className="mr-2 h-4 w-4" />
          Back
        </Button>
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
          {error || "Learning path not found"}
        </div>
      </div>
    );
  }

  const totalHours = path.courses?.reduce((sum, c) => sum + c.estimated_hours, 0) || path.estimated_hours;
  const courseCount = path.courses?.length || 0;

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => router.back()}>
          <ArrowLeftIcon className="mr-2 h-4 w-4" />
          Back
        </Button>
      </div>

      {/* Path Header */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-4">
            <div className="flex-1">
              <div className="flex items-center gap-2 mb-2">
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
                {path.is_published && <Badge variant="info">Published</Badge>}
              </div>
              <h1 className="text-2xl font-bold text-secondary-900 mb-2">
                {path.title}
              </h1>
              <p className="text-secondary-600 mb-4">{path.description}</p>
              <div className="flex flex-wrap items-center gap-4 text-sm text-secondary-500">
                <span className="flex items-center gap-1">
                  <BookOpenIcon className="h-4 w-4" />
                  {courseCount} course{courseCount !== 1 ? "s" : ""}
                </span>
                <span className="flex items-center gap-1">
                  <ClockIcon className="h-4 w-4" />
                  {totalHours} hours
                </span>
              </div>
            </div>
            <div className="flex flex-col gap-2">
              {isEnrolled ? (
                <div className="flex items-center gap-2 text-green-600">
                  <CheckCircleIcon className="h-5 w-5" />
                  <span className="font-medium">Enrolled</span>
                </div>
              ) : (
                <Button
                  variant="primary"
                  onClick={handleEnroll}
                  disabled={isEnrolling}
                >
                  {isEnrolling ? "Enrolling..." : "Enroll Now"}
                </Button>
              )}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Courses List */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <AcademicCapIcon className="h-5 w-5" />
            Courses in this Path
          </CardTitle>
        </CardHeader>
        <CardContent>
          {!path.courses || path.courses.length === 0 ? (
            <p className="text-center text-secondary-600 py-8">
              No courses available in this learning path yet.
            </p>
          ) : (
            <div className="space-y-3">
              {path.courses
                .sort((a, b) => a.sequence_order - b.sequence_order)
                .map((course, index) => (
                  <CourseCard
                    key={course.id}
                    course={course}
                    index={index + 1}
                    isEnrolled={isEnrolled}
                  />
                ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

interface CourseCardProps {
  course: Course;
  index: number;
  isEnrolled: boolean;
}

function CourseCard({ course, index, isEnrolled }: CourseCardProps) {
  return (
    <div className="flex items-center justify-between rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors">
      <div className="flex items-center gap-4">
        <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary-100 text-primary-700 font-semibold">
          {index}
        </div>
        <div className="min-w-0 flex-1">
          <h3 className="font-medium text-secondary-900">{course.title}</h3>
          <p className="text-sm text-secondary-500 line-clamp-1">
            {course.description}
          </p>
          <div className="flex items-center gap-3 mt-1 text-xs text-secondary-400">
            <span className="flex items-center gap-1">
              <ClockIcon className="h-3 w-3" />
              {course.estimated_hours}h
            </span>
          </div>
        </div>
      </div>
      <div className="ml-4">
        {isEnrolled ? (
          <Link href={`${ROUTES.TRAINEE.COURSES}/${course.id}`}>
            <Button variant="outline" size="sm">
              <PlayIcon className="mr-1 h-4 w-4" />
              Start
            </Button>
          </Link>
        ) : (
          <Badge variant="default">Locked</Badge>
        )}
      </div>
    </div>
  );
}
