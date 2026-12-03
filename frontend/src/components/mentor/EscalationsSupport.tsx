"use client";

import Link from "next/link";
import { Card, CardHeader, CardTitle, CardContent, Badge, Button, Skeleton } from "@/components/ui";
import { ExclamationCircleIcon, ChevronRightIcon } from "@heroicons/react/24/outline";
import { ROUTES } from "@/lib/constants";
import type { SupportRequestMentorResponse } from "@/types/mentor";

interface EscalationsSupportProps {
  supportRequests: SupportRequestMentorResponse[];
  isLoading: boolean;
  error?: string | null;
}

const priorityColors: Record<string, "error" | "warning" | "default"> = {
  high: "error",
  medium: "warning",
  low: "default",
};

function formatDate(dateString: string): string {
  return new Date(dateString).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
  });
}

export function EscalationsSupport({ supportRequests, isLoading, error }: EscalationsSupportProps) {
  const pendingRequests = supportRequests.filter((r) => r.status === "open" || r.status === "in_progress");

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <ExclamationCircleIcon className="h-5 w-5" />
          Escalations & Support
          {pendingRequests.length > 0 && (
            <Badge variant="error">{pendingRequests.length}</Badge>
          )}
        </CardTitle>
        {supportRequests.length > 0 && (
          <Link href={ROUTES.MENTOR.SUPPORT}>
            <Button variant="ghost" size="sm">
              View All
              <ChevronRightIcon className="ml-1 h-4 w-4" />
            </Button>
          </Link>
        )}
      </CardHeader>
      <CardContent>
        {isLoading && (
          <div className="space-y-4">
            {[1, 2].map((i) => (
              <div key={i} className="rounded-lg border border-secondary-200 p-4">
                <Skeleton className="h-4 w-48" />
                <Skeleton className="mt-2 h-3 w-full" />
                <Skeleton className="mt-2 h-5 w-16" />
              </div>
            ))}
          </div>
        )}

        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700 text-sm">
            {error}
          </div>
        )}

        {!isLoading && !error && supportRequests.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-green-100 p-3 mb-3">
              <ExclamationCircleIcon className="h-8 w-8 text-green-500" />
            </div>
            <h3 className="font-medium text-secondary-900">No Open Escalations</h3>
            <p className="mt-1 text-sm text-secondary-500 max-w-xs">
              All support requests have been resolved. Great job!
            </p>
            <p className="mt-3 text-xs text-secondary-400">
              Note: Support request API is pending implementation.
            </p>
          </div>
        )}

        {!isLoading && !error && supportRequests.length > 0 && (
          <div className="space-y-4">
            {supportRequests.slice(0, 4).map((request) => (
              <div
                key={request.id}
                className="rounded-lg border border-secondary-200 p-4"
              >
                <div className="flex items-start justify-between">
                  <p className="font-medium text-secondary-900">{request.subject}</p>
                  <Badge variant={priorityColors[request.priority] || "default"}>
                    {request.priority}
                  </Badge>
                </div>
                <p className="mt-1 text-sm text-secondary-600">{request.trainee_name}</p>
                <p className="mt-1 text-sm text-secondary-500 line-clamp-2">
                  {request.content}
                </p>
                <div className="mt-2 flex items-center justify-between">
                  <span className="text-xs text-secondary-400">
                    {formatDate(request.created_at)}
                  </span>
                  <Link href={`${ROUTES.MENTOR.SUPPORT}/${request.id}`}>
                    <Button variant="outline" size="sm">
                      Respond
                    </Button>
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
