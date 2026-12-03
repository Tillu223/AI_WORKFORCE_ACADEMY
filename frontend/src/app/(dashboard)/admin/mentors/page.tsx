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
  UserGroupIcon,
  MagnifyingGlassIcon,
  ArrowPathIcon,
} from "@heroicons/react/24/outline";
import type { MentorOverview } from "@/types/admin";

export default function AdminMentorsPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id;

  const [isLoading, setIsLoading] = useState(true);
  const [mentors, setMentors] = useState<MentorOverview[]>([]);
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
        const data = await adminService.getMentors(tenantId);
        setMentors(data);
      } catch (error) {
        console.error("Failed to fetch mentors:", error);
      } finally {
        setIsLoading(false);
      }
    }

    fetchData();
  }, [tenantId]);

  const filteredMentors = useMemo(() => {
    return mentors.filter((mentor) => {
      const matchesSearch =
        searchTerm === "" ||
        mentor.full_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        mentor.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
        mentor.department?.toLowerCase().includes(searchTerm.toLowerCase());

      const matchesStatus =
        statusFilter === "all" ||
        (statusFilter === "active" && mentor.active_trainees > 0) ||
        (statusFilter === "idle" && mentor.active_trainees === 0);

      return matchesSearch && matchesStatus;
    });
  }, [mentors, searchTerm, statusFilter]);

  const formatDate = (dateString: string | null) => {
    if (!dateString) return "Never";
    return new Date(dateString).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  };

  const handleRefresh = async () => {
    if (!tenantId) return;
    setIsLoading(true);
    try {
      const data = await adminService.getMentors(tenantId);
      setMentors(data);
    } catch (error) {
      console.error("Failed to refresh mentors:", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <ProtectedRoute allowedRoles={[ROLES.ADMIN]}>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-secondary-900">Mentor Management</h1>
            <p className="text-secondary-600">
              View mentor assignments, workload, and performance.
            </p>
          </div>
          <Button variant="outline" size="sm" onClick={handleRefresh} disabled={isLoading}>
            <ArrowPathIcon className={`mr-1 h-4 w-4 ${isLoading ? "animate-spin" : ""}`} />
            Refresh
          </Button>
        </div>

        <Card>
          <CardHeader>
            <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
              <CardTitle className="flex items-center gap-2">
                <UserGroupIcon className="h-5 w-5" />
                All Mentors ({filteredMentors.length})
              </CardTitle>
              <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
                <div className="relative">
                  <MagnifyingGlassIcon className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-secondary-400" />
                  <Input
                    placeholder="Search mentors..."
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
                  <option value="active">Active (with trainees)</option>
                  <option value="idle">Idle (no trainees)</option>
                </select>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            {isLoading && (
              <div className="space-y-4">
                {[1, 2, 3, 4, 5].map((i) => (
                  <div key={i} className="rounded-lg border border-secondary-200 p-4">
                    <div className="flex items-center gap-3">
                      <Skeleton className="h-12 w-12 rounded-full" />
                      <div>
                        <Skeleton className="h-4 w-32" />
                        <Skeleton className="mt-1 h-3 w-48" />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {!isLoading && filteredMentors.length === 0 && (
              <div className="flex flex-col items-center justify-center py-12 text-center">
                <div className="rounded-full bg-secondary-100 p-4">
                  <UserGroupIcon className="h-8 w-8 text-secondary-400" />
                </div>
                <p className="mt-3 font-medium text-secondary-900">No Mentors Found</p>
                <p className="mt-1 text-sm text-secondary-500">
                  {searchTerm || statusFilter !== "all"
                    ? "Try adjusting your search or filters."
                    : "Mentor management API is pending implementation."}
                </p>
                {!searchTerm && statusFilter === "all" && (
                  <p className="mt-2 text-xs text-secondary-400">
                    See docs/MISSING_APIS_PHASE_7_5.md for details.
                  </p>
                )}
              </div>
            )}

            {!isLoading && filteredMentors.length > 0 && (
              <div className="space-y-4">
                {filteredMentors.map((mentor) => (
                  <div
                    key={mentor.id}
                    className="rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors"
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-4">
                        <div className="flex h-12 w-12 items-center justify-center rounded-full bg-purple-100 text-purple-700 text-lg font-medium">
                          {mentor.full_name[0]?.toUpperCase() || "M"}
                        </div>
                        <div>
                          <p className="font-medium text-secondary-900">{mentor.full_name}</p>
                          <p className="text-sm text-secondary-500">{mentor.email}</p>
                        </div>
                      </div>
                      <div className="flex items-center gap-6">
                        <div className="text-center">
                          <p className="text-xl font-bold text-secondary-900">
                            {mentor.assigned_trainees}
                          </p>
                          <p className="text-xs text-secondary-500">Total Trainees</p>
                        </div>
                        <div className="text-center">
                          <p className="text-xl font-bold text-secondary-900">
                            {mentor.active_trainees}
                          </p>
                          <p className="text-xs text-secondary-500">Active</p>
                        </div>
                        <div className="text-center">
                          <p className="text-xl font-bold text-secondary-900">
                            {mentor.pending_reviews}
                          </p>
                          <p className="text-xs text-secondary-500">Pending</p>
                        </div>
                        <Badge variant={mentor.active_trainees > 0 ? "success" : "default"}>
                          {mentor.active_trainees > 0 ? "Active" : "Idle"}
                        </Badge>
                      </div>
                    </div>
                    <div className="mt-4 flex items-center justify-between text-sm text-secondary-500">
                      <span>Department: {mentor.department || "Not assigned"}</span>
                      <span>Last active: {formatDate(mentor.last_active_at)}</span>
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
