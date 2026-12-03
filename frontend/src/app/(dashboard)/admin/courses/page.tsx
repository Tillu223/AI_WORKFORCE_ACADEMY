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
  BookOpenIcon,
  MagnifyingGlassIcon,
  PlusIcon,
  ArrowPathIcon,
  ClockIcon,
  DocumentTextIcon,
  UserGroupIcon,
} from "@heroicons/react/24/outline";
import type { AdminCourse } from "@/types/admin";

export default function AdminCoursesPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id;

  const [isLoading, setIsLoading] = useState(true);
  const [courses, setCourses] = useState<AdminCourse[]>([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("all");

  useEffect(() => {
    async function fetchData() {
      if (!tenantId) {
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      try {
        const data = await adminService.getCourses(tenantId);
        setCourses(data);
      } catch (error) {
        console.error("Failed to fetch courses:", error);
      } finally {
        setIsLoading(false);
      }
    }

    fetchData();
  }, [tenantId]);

  const filteredCourses = useMemo(() => {
    return courses.filter((course) => {
      const matchesSearch =
        searchTerm === "" ||
        course.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
        course.description?.toLowerCase().includes(searchTerm.toLowerCase());

      const matchesStatus =
        statusFilter === "all" ||
        (statusFilter === "published" && course.is_published) ||
        (statusFilter === "draft" && !course.is_published);

      return matchesSearch && matchesStatus;
    });
  }, [courses, searchTerm, statusFilter]);

  const handleRefresh = async () => {
    if (!tenantId) return;
    setIsLoading(true);
    try {
      const data = await adminService.getCourses(tenantId);
      setCourses(data);
    } catch (error) {
      console.error("Failed to refresh courses:", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <ProtectedRoute allowedRoles={[ROLES.ADMIN]}>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-secondary-900">Course Management</h1>
            <p className="text-secondary-600">
              Manage courses, modules, and learning content.
            </p>
          </div>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" onClick={handleRefresh} disabled={isLoading}>
              <ArrowPathIcon className={`mr-1 h-4 w-4 ${isLoading ? "animate-spin" : ""}`} />
              Refresh
            </Button>
            <Button variant="primary" size="sm" disabled>
              <PlusIcon className="mr-1 h-4 w-4" />
              Create Course
            </Button>
          </div>
        </div>

        <Card>
          <CardHeader>
            <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
              <CardTitle className="flex items-center gap-2">
                <BookOpenIcon className="h-5 w-5" />
                All Courses ({filteredCourses.length})
              </CardTitle>
              <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
                <div className="relative">
                  <MagnifyingGlassIcon className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-secondary-400" />
                  <Input
                    placeholder="Search courses..."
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

            {!isLoading && filteredCourses.length === 0 && (
              <div className="flex flex-col items-center justify-center py-12 text-center">
                <div className="rounded-full bg-secondary-100 p-4">
                  <BookOpenIcon className="h-8 w-8 text-secondary-400" />
                </div>
                <p className="mt-3 font-medium text-secondary-900">No Courses Found</p>
                <p className="mt-1 text-sm text-secondary-500">
                  {searchTerm || statusFilter !== "all"
                    ? "Try adjusting your search or filters."
                    : "No courses have been created yet."}
                </p>
              </div>
            )}

            {!isLoading && filteredCourses.length > 0 && (
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {filteredCourses.map((course) => (
                  <div
                    key={course.id}
                    className="rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors"
                  >
                    <div className="flex items-start justify-between">
                      <h3 className="font-medium text-secondary-900 line-clamp-1">
                        {course.title}
                      </h3>
                      <Badge variant={course.is_published ? "success" : "default"}>
                        {course.is_published ? "Published" : "Draft"}
                      </Badge>
                    </div>
                    {course.description && (
                      <p className="mt-2 text-sm text-secondary-600 line-clamp-2">
                        {course.description}
                      </p>
                    )}
                    <div className="mt-4 flex items-center gap-4 text-sm text-secondary-500">
                      <span className="flex items-center gap-1">
                        <ClockIcon className="h-4 w-4" />
                        {course.estimated_hours}h
                      </span>
                      <span className="flex items-center gap-1">
                        <DocumentTextIcon className="h-4 w-4" />
                        {course.module_count} modules
                      </span>
                      <span className="flex items-center gap-1">
                        <UserGroupIcon className="h-4 w-4" />
                        {course.enrollment_count}
                      </span>
                    </div>
                    {course.instructor_name && (
                      <p className="mt-2 text-xs text-secondary-400">
                        Instructor: {course.instructor_name}
                      </p>
                    )}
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
