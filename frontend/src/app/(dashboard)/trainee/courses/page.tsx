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
  BookOpenIcon,
  ClockIcon,
  ArrowRightIcon,
  FunnelIcon,
} from "@heroicons/react/24/outline";
import type { Course } from "@/types/learning";

export default function CoursesPage() {
  const { user } = useAuthStore();
  const [courses, setCourses] = useState<Course[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showPublishedOnly, setShowPublishedOnly] = useState(true);

  useEffect(() => {
    if (!user) return;

    const loadCourses = async () => {
      setIsLoading(true);
      setError(null);
      try {
        const data = await learningService.getCourses(user.tenant_id);
        setCourses(data);
      } catch (err) {
        setError("Failed to load courses");
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };

    loadCourses();
  }, [user]);

  const filteredCourses = showPublishedOnly
    ? courses.filter((c) => c.is_published)
    : courses;

  if (!user) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <p className="text-secondary-600">Please log in to view courses.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-secondary-900">
            Course Catalog
          </h1>
          <p className="mt-1 text-secondary-600">
            Browse available courses and start learning
          </p>
        </div>
        <Link href={ROUTES.TRAINEE.MY_LEARNING}>
          <Button variant="outline">
            My Learning
            <ArrowRightIcon className="ml-2 h-4 w-4" />
          </Button>
        </Link>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="py-4">
          <div className="flex items-center gap-4">
            <span className="flex items-center gap-2 text-sm font-medium text-secondary-700">
              <FunnelIcon className="h-4 w-4" />
              Filter:
            </span>
            <div className="flex gap-2">
              <Button
                variant={showPublishedOnly ? "primary" : "outline"}
                size="sm"
                onClick={() => setShowPublishedOnly(true)}
              >
                Published
              </Button>
              <Button
                variant={!showPublishedOnly ? "primary" : "outline"}
                size="sm"
                onClick={() => setShowPublishedOnly(false)}
              >
                All Courses
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
          {error}
        </div>
      )}

      {/* Courses Grid */}
      {isLoading ? (
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <Skeleton key={i} className="h-64 w-full" />
          ))}
        </div>
      ) : filteredCourses.length === 0 ? (
        <Card>
          <CardContent className="py-12">
            <div className="flex flex-col items-center justify-center text-center">
              <div className="rounded-full bg-secondary-100 p-4 mb-4">
                <BookOpenIcon className="h-8 w-8 text-secondary-400" />
              </div>
              <h3 className="text-lg font-medium text-secondary-900 mb-2">
                No courses found
              </h3>
              <p className="text-secondary-600">
                {showPublishedOnly
                  ? "No published courses available. Check back later!"
                  : "No courses are available at this time."}
              </p>
            </div>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {filteredCourses.map((course) => (
            <CourseCard key={course.id} course={course} />
          ))}
        </div>
      )}
    </div>
  );
}

interface CourseCardProps {
  course: Course;
}

function CourseCard({ course }: CourseCardProps) {
  return (
    <Card className="flex flex-col h-full hover:shadow-lg transition-shadow">
      <CardHeader className="pb-2">
        <div className="flex items-start justify-between">
          <Badge variant={course.is_published ? "success" : "default"}>
            {course.is_published ? "Published" : "Draft"}
          </Badge>
          <div className="flex items-center text-sm text-secondary-500">
            <ClockIcon className="mr-1 h-4 w-4" />
            {course.estimated_hours}h
          </div>
        </div>
      </CardHeader>
      <CardContent className="flex-1 flex flex-col">
        <CardTitle className="text-lg mb-2">{course.title}</CardTitle>
        <p className="text-sm text-secondary-600 line-clamp-3 flex-1">
          {course.description}
        </p>
        <div className="mt-4 pt-4 border-t border-secondary-100">
          <Link href={`${ROUTES.TRAINEE.COURSES}/${course.id}`}>
            <Button variant="primary" size="sm" className="w-full">
              View Course
              <ArrowRightIcon className="ml-2 h-4 w-4" />
            </Button>
          </Link>
        </div>
      </CardContent>
    </Card>
  );
}
