"use client";

import Link from "next/link";
import { Card, CardHeader, CardTitle, CardContent, Progress, Badge, Button, SkeletonList } from "@/components/ui";
import { BookOpenIcon, ArrowRightIcon } from "@heroicons/react/24/outline";
import type { EnrolledLearningPath } from "@/types/learning";
import { ROUTES } from "@/lib/constants";

interface MyLearningProps {
  enrolledPaths: EnrolledLearningPath[];
  isLoading: boolean;
  error?: string | null;
}

export function MyLearning({ enrolledPaths, isLoading, error }: MyLearningProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <BookOpenIcon className="h-5 w-5" />
          My Learning
        </CardTitle>
        <Link href={ROUTES.TRAINEE.COURSES}>
          <Button variant="ghost" size="sm">
            View All
            <ArrowRightIcon className="ml-1 h-4 w-4" />
          </Button>
        </Link>
      </CardHeader>
      <CardContent>
        {isLoading && <SkeletonList count={3} />}

        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700 text-sm">
            {error}
          </div>
        )}

        {!isLoading && !error && enrolledPaths.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-3 mb-3">
              <BookOpenIcon className="h-6 w-6 text-secondary-400" />
            </div>
            <p className="text-secondary-600 mb-3">No learning paths enrolled yet</p>
            <Link href={ROUTES.TRAINEE.COURSES}>
              <Button variant="primary" size="sm">
                Browse Learning Paths
              </Button>
            </Link>
          </div>
        )}

        {!isLoading && !error && enrolledPaths.length > 0 && (
          <div className="space-y-4">
            {enrolledPaths.slice(0, 3).map((path) => (
              <div
                key={path.id}
                className="flex items-center justify-between rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors"
              >
                <div className="min-w-0 flex-1">
                  <h3 className="font-medium text-secondary-900 truncate">{path.title}</h3>
                  <p className="text-sm text-secondary-500 mt-1">
                    {path.courses_completed} of {path.total_courses} courses completed
                  </p>
                  <div className="mt-2 flex items-center gap-4">
                    <Progress value={path.progress_percentage} size="sm" className="max-w-xs" />
                    <span className="text-sm text-secondary-600">{path.progress_percentage}%</span>
                  </div>
                </div>
                <div className="ml-4 flex items-center gap-2">
                  <Badge variant={path.progress_percentage === 100 ? "success" : "info"}>
                    {path.progress_percentage === 100 ? "Completed" : "In Progress"}
                  </Badge>
                  <Button variant="outline" size="sm">
                    Continue
                  </Button>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
