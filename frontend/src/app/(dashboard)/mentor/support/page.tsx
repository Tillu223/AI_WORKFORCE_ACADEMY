"use client";

import { useState, useEffect, useCallback } from "react";
import { Card, CardHeader, CardTitle, CardContent, Button, Badge, Skeleton } from "@/components/ui";
import { ExclamationCircleIcon } from "@heroicons/react/24/outline";
import { mentorService } from "@/services/mentorService";
import { useAuthStore } from "@/stores";
import { ROUTES } from "@/lib/constants";
import Link from "next/link";
import type { SupportRequest } from "@/types/mentor";

export default function MentorSupportPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id ?? 1;
  const [supportRequests, setSupportRequests] = useState<SupportRequest[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [statusFilter, setStatusFilter] = useState<string>("all");

  const fetchSupportRequests = useCallback(async () => {
    try {
      setIsLoading(true);
      const data = await mentorService.getSupportRequests(tenantId);
      setSupportRequests(data);
      setError(null);
    } catch (err) {
      setError("Failed to load support requests");
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  }, [tenantId]);

  useEffect(() => {
    fetchSupportRequests();
  }, [fetchSupportRequests]);

  const filteredRequests = supportRequests.filter((request) => {
    if (statusFilter === "all") return true;
    return request.status === statusFilter;
  });

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  };

  const priorityColors: Record<string, "error" | "warning" | "info" | "default"> = {
    urgent: "error",
    high: "error",
    normal: "warning",
    low: "default",
  };

  const statusColors: Record<string, "error" | "warning" | "success" | "default"> = {
    open: "error",
    in_progress: "warning",
    resolved: "success",
    closed: "default",
  };

  return (
    <div className="p-6">
      <div className="mx-auto max-w-7xl">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-secondary-900">Support Requests</h1>
          <p className="mt-1 text-secondary-600">
            Manage escalations and support requests from your trainees
          </p>
        </div>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <ExclamationCircleIcon className="h-5 w-5" />
              All Requests
            </CardTitle>
            <div className="flex gap-2">
              {["all", "open", "in_progress", "resolved", "closed"].map((status) => (
                <Button
                  key={status}
                  variant={statusFilter === status ? "primary" : "outline"}
                  size="sm"
                  onClick={() => setStatusFilter(status)}
                >
                  {status === "all" ? "All" : status.replace("_", " ")}
                </Button>
              ))}
            </div>
          </CardHeader>
          <CardContent>
            {isLoading && (
              <div className="space-y-4">
                {[1, 2, 3, 4].map((i) => (
                  <div key={i} className="rounded-lg border border-secondary-200 p-4">
                    <Skeleton className="h-5 w-48" />
                    <Skeleton className="mt-2 h-4 w-32" />
                    <Skeleton className="mt-2 h-16 w-full" />
                  </div>
                ))}
              </div>
            )}

            {error && (
              <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
                {error}
              </div>
            )}

            {!isLoading && !error && filteredRequests.length === 0 && (
              <div className="flex flex-col items-center justify-center py-12 text-center">
                <div className="rounded-full bg-green-100 p-4 mb-4">
                  <ExclamationCircleIcon className="h-10 w-10 text-green-500" />
                </div>
                <h3 className="font-medium text-secondary-900 text-lg">No Support Requests</h3>
                <p className="mt-2 text-secondary-500 max-w-md">
                  {statusFilter !== "all"
                    ? `No ${statusFilter.replace("_", " ")} requests found.`
                    : "There are no support requests from your trainees. Great job!"}
                </p>
                <p className="mt-4 text-sm text-secondary-400">
                  Note: Support request API is pending implementation.
                </p>
              </div>
            )}

            {!isLoading && !error && filteredRequests.length > 0 && (
              <div className="space-y-4">
                {filteredRequests.map((request) => (
                  <div
                    key={request.id}
                    className="rounded-lg border border-secondary-200 p-4"
                  >
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="font-medium text-secondary-900">{request.subject}</p>
                        <p className="text-sm text-secondary-600">From: {request.trainee_name}</p>
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge variant={priorityColors[request.priority] || "default"}>
                          {request.priority}
                        </Badge>
                        <Badge variant={statusColors[request.status] || "default"}>
                          {request.status.replace("_", " ")}
                        </Badge>
                      </div>
                    </div>
                    <p className="mt-3 text-secondary-700">{request.description}</p>
                    <div className="mt-3 flex items-center justify-between text-sm">
                      <span className="text-secondary-500">
                        Created: {formatDate(request.created_at)}
                        {request.resolved_at && ` | Resolved: ${formatDate(request.resolved_at)}`}
                      </span>
                      <Link href={`${ROUTES.MENTOR.SUPPORT}/${request.id}`}>
                        <Button variant="outline" size="sm">
                          {request.status === "open" ? "Respond" : "View Details"}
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
    </div>
  );
}
