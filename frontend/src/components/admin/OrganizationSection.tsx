"use client";

import { Card, CardHeader, CardTitle, CardContent, Button, Badge, Skeleton } from "@/components/ui";
import { BuildingOfficeIcon } from "@heroicons/react/24/outline";
import type { Tenant, TenantStats } from "@/types/admin";

interface OrganizationSectionProps {
  tenants: Tenant[];
  tenantStats: TenantStats | null;
  isLoading: boolean;
}

export function OrganizationSection({
  tenants,
  tenantStats,
  isLoading,
}: OrganizationSectionProps) {
  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  };

  if (isLoading) {
    return (
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BuildingOfficeIcon className="h-5 w-5" />
            Organization Management
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {[1, 2].map((i) => (
              <div key={i} className="rounded-lg border border-secondary-200 p-4">
                <Skeleton className="h-5 w-48" />
                <Skeleton className="mt-2 h-4 w-32" />
                <div className="mt-4 grid grid-cols-4 gap-4">
                  <Skeleton className="h-12 w-full" />
                  <Skeleton className="h-12 w-full" />
                  <Skeleton className="h-12 w-full" />
                  <Skeleton className="h-12 w-full" />
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  const hasNoData = tenants.length === 0 && !tenantStats;

  return (
    <Card className="mb-8">
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <BuildingOfficeIcon className="h-5 w-5" />
          Organization Management
        </CardTitle>
        <Button variant="outline" size="sm" disabled>
          Manage Organizations
        </Button>
      </CardHeader>
      <CardContent>
        {hasNoData && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-4">
              <BuildingOfficeIcon className="h-8 w-8 text-secondary-400" />
            </div>
            <p className="mt-3 font-medium text-secondary-900">Organization Data Unavailable</p>
            <p className="mt-1 text-sm text-secondary-500">
              Tenant management API is pending implementation.
            </p>
            <p className="mt-2 text-xs text-secondary-400">
              See docs/MISSING_APIS_PHASE_7_5.md for details.
            </p>
          </div>
        )}

        {tenants.length > 0 && (
          <div className="space-y-4">
            {tenants.map((tenant) => (
              <div
                key={tenant.id}
                className="rounded-lg border border-secondary-200 p-4"
              >
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-secondary-900">{tenant.name}</p>
                    <p className="text-sm text-secondary-500">{tenant.subdomain}</p>
                  </div>
                  <Badge variant={tenant.is_active ? "success" : "default"}>
                    {tenant.is_active ? "Active" : "Inactive"}
                  </Badge>
                </div>
                <div className="mt-4 grid grid-cols-2 gap-4 md:grid-cols-4">
                  <div className="rounded-lg bg-secondary-50 p-3 text-center">
                    <p className="text-lg font-bold text-secondary-900">
                      {tenantStats?.total_users ?? 0}
                    </p>
                    <p className="text-xs text-secondary-500">Total Users</p>
                  </div>
                  <div className="rounded-lg bg-secondary-50 p-3 text-center">
                    <p className="text-lg font-bold text-secondary-900">
                      {tenantStats?.active_users ?? 0}
                    </p>
                    <p className="text-xs text-secondary-500">Active Users</p>
                  </div>
                  <div className="rounded-lg bg-secondary-50 p-3 text-center">
                    <p className="text-lg font-bold text-secondary-900">
                      {tenantStats?.total_courses ?? 0}
                    </p>
                    <p className="text-xs text-secondary-500">Courses</p>
                  </div>
                  <div className="rounded-lg bg-secondary-50 p-3 text-center">
                    <p className="text-lg font-bold text-secondary-900">
                      {tenantStats?.total_learning_paths ?? 0}
                    </p>
                    <p className="text-xs text-secondary-500">Learning Paths</p>
                  </div>
                </div>
                <p className="mt-3 text-xs text-secondary-400">
                  Created: {formatDate(tenant.created_at)}
                </p>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
