"use client";

import { useEffect, useState, useMemo } from "react";
import { ProtectedRoute } from "@/components/auth";
import { ROLES } from "@/lib/constants";
import { useAuthStore } from "@/stores";
import { adminService } from "@/services/adminService";
import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
  Button,
  Badge,
  Skeleton,
  Input,
} from "@/components/ui";
import {
  AcademicCapIcon,
  MagnifyingGlassIcon,
  PlusIcon,
  ArrowPathIcon,
  ClockIcon,
  BookOpenIcon,
  UserGroupIcon,
} from "@heroicons/react/24/outline";
import type { AdminLearningPath } from "@/types/admin";

export default function AdminLearningPathsPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id;

  const [isLoading, setIsLoading] = useState(true);
  const [learningPaths, setLearningPaths] = useState<AdminLearningPath[]>([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [difficultyFilter, setDifficultyFilter] = useState<string>("all");

  useEffect(() => {
    async function fetchData() {
      if (!tenantId) {
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      try {
        const data = await adminService.getLearningPaths(tenantId);
        setLearningPaths(data);
      } catch (error) {
        console.error("Failed to fetch learning paths:", error);
      } finally {
        setIsLoading(false);
      }
    }

    fetchData();
  }, [tenantId]);

  const filteredPaths = useMemo(() => {
    return learningPaths.filter((path) => {
      const matchesSearch =
        searchTerm === "" ||
        path.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
        path.description?.toLowerCase().includes(searchTerm.toLowerCase());

      const matchesStatus =
        statusFilter === "all" ||
        (statusFilter === "published" && path.is_published) ||
        (statusFilter === "draft" && !path.is_published);

      const matchesDifficulty =
        difficultyFilter === "all" || path.difficulty_level === difficultyFilter;

      return matchesSearch && matchesStatus && matchesDifficulty;
    });
  }, [learningPaths, searchTerm, statusFilter, difficultyFilter]);

  const getDifficultyColor = (level: string) => {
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

  const handleRefresh = async () => {
    if (!tenantId) return;
    setIsLoading(true);
    try {
      const data = await adminService.getLearningPaths(tenantId);
      setLearningPaths(data);
    } catch (error) {
      console.error("Failed to refresh learning paths:", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <ProtectedRoute allowedRoles={[ROLES.ADMIN]}>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-secondary-900">Learning Path Management</h1>
            <p className="text-secondary-600">
              Manage learning paths and their associated courses.
            </p>
          </div>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" onClick={handleRefresh} disabled={isLoading}>
              <ArrowPathIcon className={`mr-1 h-4 w-4 ${isLoading ? "animate-spin" : ""}`} />
              Refresh
            </Button>
            <Button variant="primary" size="sm" disabled>
              <PlusIcon className="mr-1 h-4 w-4" />
              Create Path
            </Button>
          </div>
        </div>

        <Card>
          <CardHeader>
            <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
              <CardTitle className="flex items-center gap-2">
                <AcademicCapIcon className="h-5 w-5" />
                All Learning Paths ({filteredPaths.length})
              </CardTitle>
              <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
                <div className="relative">
                  <MagnifyingGlassIcon className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-secondary-400" />
                  <Input
                    placeholder="Search learning paths"
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="pl-9 w-64"
                  />
                </div>
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="rounded-md border border-secondary-300 px-3 py-2 text-sm"
                >
                  <option value="all">All Status</option>
                  <option value="published">Published</option>
                  <option value="draft">Draft</option>
                </select>
                <select
                  value={difficultyFilter}
                  onChange={(e) => setDifficultyFilter(e.target.value)}
                  className="rounded-md border border-secondary-300 px-3 py-2 text-sm"
                >
                  <option value="all">All Levels</option>
                  <option value="beginner">Beginner</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                </select>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            {isLoading && (
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {[1, 2, 3, 4, 5, 6].map((i) => (
                  <div key={i} className="rounded-lg border border-secondary-200 p-4">
                    <Skeleton className="h-5 w-48" />
                    <Skeleton className="mt-2 h-4 w-full" />
                    <Skeleton className="mt-4 h-8 w-full" />
                  </div>
                ))}
              </div>
            )}

            {!isLoading && filteredPaths.length === 0 && (
              <div className="flex flex-col items-center justify-center py-12 text-center">
                <div className="rounded-full bg-secondary-100 p-4">
                  <AcademicCapIcon className="h-8 w-8 text-secondary-400" />
                </div>
                <p className="mt-3 font-medium text-secondary-900">No Learning Paths Found</p>
                <p className="mt-1 text-sm text-secondary-500">
                  {searchTerm || statusFilter !== "all" || difficultyFilter !== "all"
                    ? "Try adjusting your search or filters."
                    : "No learning paths have been created yet."}
                </p>
              </div>
            )}

            {!isLoading && filteredPaths.length > 0 && (
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {filteredPaths.map((path) => (
                  <div
                    key={path.id}
                    className="rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors"
                  >
                    <div className="flex items-start justify-between">
                      <h3 className="font-medium text-secondary-900 line-clamp-1">
                        {path.title}
                      </h3>
                      <Badge variant={path.is_published ? "success" : "default"}>
                        {path.is_published ? "Published" : "Draft"}
                      </Badge>
                    </div>
                    {path.description && (
                      <p className="mt-2 text-sm text-secondary-600 line-clamp-2">
                        {path.description}
                      </p>
                    )}
                    <div className="mt-4 flex items-center gap-4 text-sm text-secondary-500">
                      <span className="flex items-center gap-1">
                        <ClockIcon className="h-4 w-4" />
                        {path.estimated_hours}h
                      </span>
                      <span className="flex items-center gap-1">
                        <BookOpenIcon className="h-4 w-4" />
                        {path.course_count} courses
                      </span>
                      <span className="flex items-center gap-1">
                        <UserGroupIcon className="h-4 w-4" />
                        {path.enrollment_count}
                      </span>
                    </div>
                    <div className="mt-3">
                      <Badge variant={getDifficultyColor(path.difficulty_level)}>
                        {path.difficulty_level.charAt(0).toUpperCase() +
                          path.difficulty_level.slice(1)}
                      </Badge>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </ProtectedRoute>
  );
}
