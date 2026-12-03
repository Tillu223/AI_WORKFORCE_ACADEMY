"use client";

import Link from "next/link";
import { Card, CardHeader, CardTitle, CardContent, Badge, Button, SkeletonList } from "@/components/ui";
import { SparklesIcon, ArrowRightIcon, ClockIcon } from "@heroicons/react/24/outline";
import type { LearningPath } from "@/types/learning";
import { ROUTES } from "@/lib/constants";

interface RecommendedLearningProps {
  paths: LearningPath[];
  isLoading: boolean;
  error?: string | null;
  onEnroll: (pathId: number) => void;
  enrollingPathId?: number | null;
}

const difficultyColors = {
  beginner: "success",
  intermediate: "warning",
  advanced: "error",
} as const;

export function RecommendedLearning({
  paths,
  isLoading,
  error,
  onEnroll,
  enrollingPathId,
}: RecommendedLearningProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <SparklesIcon className="h-5 w-5" />
          Recommended for You
        </CardTitle>
        <Link href={ROUTES.TRAINEE.COURSES}>
          <Button variant="ghost" size="sm">
            Browse All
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

        {!isLoading && !error && paths.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-3 mb-3">
              <SparklesIcon className="h-6 w-6 text-secondary-400" />
            </div>
            <p className="text-secondary-600">No recommendations available</p>
            <p className="text-sm text-secondary-500 mt-1">
              Complete more courses to get personalized suggestions
            </p>
          </div>
        )}

        {!isLoading && !error && paths.length > 0 && (
          <div className="space-y-4">
            {paths.slice(0, 3).map((path) => (
              <div
                key={path.id}
                className="flex items-center justify-between rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors"
              >
                <div className="min-w-0 flex-1">
                  <h3 className="font-medium text-secondary-900 truncate">{path.title}</h3>
                  <p className="text-sm text-secondary-500 mt-1 line-clamp-2">
                    {path.description}
                  </p>
                  <div className="mt-2 flex items-center gap-3">
                    <Badge variant={difficultyColors[path.difficulty_level]}>
                      {path.difficulty_level}
                    </Badge>
                    <span className="flex items-center text-sm text-secondary-500">
                      <ClockIcon className="mr-1 h-4 w-4" />
                      {path.estimated_hours}h
                    </span>
                  </div>
                </div>
                <div className="ml-4">
                  <Button
                    variant="primary"
                    size="sm"
                    onClick={() => onEnroll(path.id)}
                    isLoading={enrollingPathId === path.id}
                    disabled={enrollingPathId !== null}
                  >
                    Enroll
                  </Button>
                </div>
              </div>
            ))}
          </div>
        )}

        <p className="mt-4 text-xs text-secondary-400 text-center">
          Recommendations based on your learning history and interests
        </p>
      </CardContent>
    </Card>
  );
}
