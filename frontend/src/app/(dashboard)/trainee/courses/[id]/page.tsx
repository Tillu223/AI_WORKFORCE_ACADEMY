"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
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
  Progress,
} from "@/components/ui";
import { ROUTES } from "@/lib/constants";
import {
  ArrowLeftIcon,
  BookOpenIcon,
  ClockIcon,
  DocumentTextIcon,
  ClipboardDocumentCheckIcon,
  CheckCircleIcon,
} from "@heroicons/react/24/outline";
import { CheckCircleIcon as CheckCircleIconSolid } from "@heroicons/react/24/solid";
import type { Course, Assessment, CourseProgress, LessonProgressWithDetails } from "@/types/learning";

export default function CourseDetailPage() {
  const params = useParams();
  const router = useRouter();
  const { user } = useAuthStore();
  const [course, setCourse] = useState<Course | null>(null);
  const [assessments, setAssessments] = useState<Assessment[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [courseProgress, setCourseProgress] = useState<CourseProgress | null>(null);
  const [completedLessons, setCompletedLessons] = useState<Set<number>>(new Set());
  const [togglingLesson, setTogglingLesson] = useState<number | null>(null);

  const courseId = Number(params.id);

  useEffect(() => {
    if (!courseId || isNaN(courseId)) {
      setError("Invalid course ID");
      setIsLoading(false);
      return;
    }

    const loadCourse = async () => {
      setIsLoading(true);
      setError(null);
      try {
        const [courseData, assessmentData, progressData] = await Promise.all([
          learningService.getCourse(courseId),
          learningService.getAssessments(courseId),
          progressService.getCourseProgress(courseId).catch(() => null),
        ]);
        setCourse(courseData);
        setAssessments(assessmentData.filter(a => a.is_published));
        setCourseProgress(progressData);
        if (progressData?.lesson_progress) {
          const completed = new Set<number>(
            progressData.lesson_progress
              .filter((l: LessonProgressWithDetails) => l.is_completed)
              .map((l: LessonProgressWithDetails) => l.lesson_id)
          );
          setCompletedLessons(completed);
        }
      } catch (err) {
        setError("Failed to load course details");
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };

    loadCourse();
  }, [courseId]);

  const toggleLessonCompletion = async (lessonId: number) => {
    setTogglingLesson(lessonId);
    try {
      const isCompleted = completedLessons.has(lessonId);
      if (isCompleted) {
        await progressService.markLessonIncomplete(lessonId);
        setCompletedLessons((prev) => {
          const next = new Set(prev);
          next.delete(lessonId);
          return next;
        });
      } else {
        await progressService.markLessonComplete(lessonId);
        setCompletedLessons((prev) => new Set(prev).add(lessonId));
      }
      const progressData = await progressService.getCourseProgress(courseId).catch(() => null);
      setCourseProgress(progressData);
    } catch (err) {
      console.error("Failed to toggle lesson completion:", err);
    } finally {
      setTogglingLesson(null);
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

  if (error || !course) {
    return (
      <div className="space-y-4">
        <Button variant="ghost" onClick={() => router.back()}>
          <ArrowLeftIcon className="mr-2 h-4 w-4" />
          Back
        </Button>
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
          {error || "Course not found"}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => router.back()}>
          <ArrowLeftIcon className="mr-2 h-4 w-4" />
          Back
        </Button>
      </div>

      {/* Course Header */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-4">
            <div className="flex-1">
              <div className="flex items-center gap-2 mb-2">
                {course.is_published && <Badge variant="success">Published</Badge>}
              </div>
              <h1 className="text-2xl font-bold text-secondary-900 mb-2">
                {course.title}
              </h1>
              <p className="text-secondary-600 mb-4">{course.description}</p>
              <div className="flex flex-wrap items-center gap-4 text-sm text-secondary-500">
                <span className="flex items-center gap-1">
                  <ClockIcon className="h-4 w-4" />
                  {course.estimated_hours} hours estimated
                </span>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Course Progress */}
      {courseProgress && (
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <CheckCircleIcon className="h-5 w-5 text-primary-600" />
                <span className="font-medium text-secondary-900">Your Progress</span>
              </div>
              <span className="text-sm font-medium text-secondary-700">
                {courseProgress.completed_lessons} / {courseProgress.total_lessons} lessons
              </span>
            </div>
            <Progress value={courseProgress.progress_percentage} className="h-3" />
            <p className="text-sm text-secondary-500 mt-2">
              {courseProgress.progress_percentage.toFixed(0)}% complete
            </p>
          </CardContent>
        </Card>
      )}

      {/* Course Content Notice */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BookOpenIcon className="h-5 w-5" />
            Course Content
          </CardTitle>
        </CardHeader>
        <CardContent>
          {course.modules && course.modules.length > 0 ? (
            <div className="space-y-4">
              {course.modules
                .sort((a, b) => a.sequence_order - b.sequence_order)
                .map((module, index) => (
                  <div
                    key={module.id}
                    className="rounded-lg border border-secondary-200 p-4"
                  >
                    <div className="flex items-center gap-3 mb-2">
                      <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary-100 text-primary-700 text-sm font-semibold">
                        {index + 1}
                      </div>
                      <h3 className="font-medium text-secondary-900">
                        {module.title}
                      </h3>
                    </div>
                    <p className="text-sm text-secondary-600 ml-11">
                      {module.description}
                    </p>
                    {module.lessons && module.lessons.length > 0 && (
                      <div className="ml-11 mt-3 space-y-2">
                        {module.lessons
                          .sort((a, b) => a.sequence_order - b.sequence_order)
                          .map((lesson) => {
                            const isCompleted = completedLessons.has(lesson.id);
                            const isToggling = togglingLesson === lesson.id;
                            return (
                              <div
                                key={lesson.id}
                                className="flex items-center gap-2 text-sm"
                              >
                                <button
                                  onClick={() => toggleLessonCompletion(lesson.id)}
                                  disabled={isToggling}
                                  className="flex items-center gap-2 hover:bg-secondary-100 rounded px-1 py-0.5 transition-colors disabled:opacity-50"
                                  title={isCompleted ? "Mark as incomplete" : "Mark as complete"}
                                >
                                  {isCompleted ? (
                                    <CheckCircleIconSolid className="h-5 w-5 text-green-500" />
                                  ) : (
                                    <div className="h-5 w-5 rounded-full border-2 border-secondary-300 hover:border-primary-500" />
                                  )}
                                  <span className={isCompleted ? "text-secondary-500 line-through" : "text-secondary-700"}>
                                    {lesson.title}
                                  </span>
                                </button>
                                <span className="text-secondary-400">
                                  ({lesson.duration_minutes} min)
                                </span>
                              </div>
                            );
                          })}
                      </div>
                    )}
                  </div>
                ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center py-12 text-center">
              <div className="rounded-full bg-secondary-100 p-4 mb-4">
                <DocumentTextIcon className="h-8 w-8 text-secondary-400" />
              </div>
              <h3 className="text-lg font-medium text-secondary-900 mb-2">
                Course content coming soon
              </h3>
              <p className="text-secondary-600 max-w-md">
                The detailed modules and lessons for this course are being prepared.
                Check back soon for the full learning content.
              </p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Assessments Section */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <ClipboardDocumentCheckIcon className="h-5 w-5" />
            Quizzes & Assessments
          </CardTitle>
        </CardHeader>
        <CardContent>
          {assessments.length === 0 ? (
            <p className="text-center text-secondary-600 py-8">
              No assessments available for this course yet.
            </p>
          ) : (
            <div className="space-y-3">
              {assessments.map((assessment) => (
                <div
                  key={assessment.id}
                  className="flex items-center justify-between rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors"
                >
                  <div className="min-w-0 flex-1">
                    <h3 className="font-medium text-secondary-900">
                      {assessment.title}
                    </h3>
                    <p className="text-sm text-secondary-500 line-clamp-1 mt-1">
                      {assessment.description}
                    </p>
                    <div className="flex items-center gap-4 mt-2 text-xs text-secondary-400">
                      <span>
                        {assessment.time_limit_minutes} minutes
                      </span>
                      <span>
                        Pass: {assessment.passing_score}%
                      </span>
                      {assessment.max_attempts && (
                        <span>{assessment.max_attempts} attempts max</span>
                      )}
                    </div>
                  </div>
                  <div className="ml-4">
                    <Link href={`${ROUTES.TRAINEE.ASSESSMENTS}/${assessment.id}`}>
                      <Button variant="primary" size="sm">
                        Start Quiz
                      </Button>
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
