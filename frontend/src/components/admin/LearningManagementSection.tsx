"use client";

import { Card, CardHeader, CardTitle, CardContent, Button, Badge, Skeleton } from "@/components/ui";
import { BookOpenIcon } from "@heroicons/react/24/outline";
import Link from "next/link";
import { ROUTES } from "@/lib/constants";
import type { AdminLearningPath } from "@/types/admin";

interface LearningManagementSectionProps {
  learningPaths: AdminLearningPath[];
  isLoading: boolean;
}

export function LearningManagementSection({
  learningPaths,
  isLoading,
}: LearningManagementSectionProps) {
  const displayPaths = learningPaths.slice(0, 5);

  const getDifficultyColor = (level: string): "success" | "warning" | "error" | "default" => {
    switch (level) {
      case "beginner":
        return "success";
      case "intermediate":
        return "warning";
      case "advanced":
        return "error";
      default:
        return "default";
    }
  };

  if (isLoading) {
    return (
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BookOpenIcon className="h-5 w-5" />
            Learning Path & Course Management
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[1, 2, 3, 4, 5].map((i) => (
              <div key={i} className="rounded-lg border border-secondary-200 p-4">
                <Skeleton className="h-5 w-64" />
                <Skeleton className="mt-2 h-4 w-full" />
                <div className="mt-3 flex gap-2">
                  <Skeleton className="h-6 w-20" />
                  <Skeleton className="h-6 w-16" />
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="mb-8">
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <BookOpenIcon className="h-5 w-5" />
          Learning Path & Course Management
        </CardTitle>
        <div className="flex gap-2">
          <Link href={ROUTES.ADMIN.CONTENT}>
            <Button variant="outline" size="sm">View All Paths</Button>
          </Link>
        </div>
      </CardHeader>
      <CardContent>
        {displayPaths.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-4">
              <BookOpenIcon className="h-8 w-8 text-secondary-400" />
            </div>
            <p className="mt-3 font-medium text-secondary-900">No Learning Paths</p>
            <p className="mt-1 text-sm text-secondary-500">
              No learning paths have been created yet.
            </p>
          </div>
        )}

        {displayPaths.length > 0 && (
          <div className="space-y-3">
            {displayPaths.map((path) => (
              <div
                key={path.id}
                className="rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50"
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <p className="font-medium text-secondary-900">{path.title}</p>
                    <p className="mt-1 text-sm text-secondary-500 line-clamp-2">
                      {path.description}
                    </p>
                  </div>
                  <div className="flex items-center gap-2 ml-4">
                    <Badge variant={getDifficultyColor(path.difficulty_level)}>
                      {path.difficulty_level}
                    </Badge>
                    <Badge variant={path.is_published ? "success" : "default"}>
                      {path.is_published ? "Published" : "Draft"}
                    </Badge>
                  </div>
                </div>
                <div className="mt-3 flex items-center gap-4 text-sm text-secondary-500">
                  <span>{path.estimated_hours} hours</span>
                  <span>{path.total_courses} courses</span>
                  <span>{path.total_enrollments} enrollments</span>
                </div>
              </div>
            ))}
          </div>
        )}

        {learningPaths.length > 5 && (
          <div className="mt-4 text-center">
            <Link href={ROUTES.ADMIN.CONTENT}>
              <Button variant="ghost" size="sm">
                View all {learningPaths.length} learning paths
              </Button>
            </Link>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
