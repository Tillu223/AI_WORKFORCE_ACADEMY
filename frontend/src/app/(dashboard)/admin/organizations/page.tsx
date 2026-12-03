"use client";

import { useEffect, useState } from "react";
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
} from "@/components/ui";
import {
  BuildingOfficeIcon,
  PlusIcon,
  ArrowPathIcon,
} from "@heroicons/react/24/outline";
import type { Tenant, TenantStats } from "@/types/admin";

export default function AdminOrganizationsPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id;

  const [isLoading, setIsLoading] = useState(true);
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const [currentTenantStats, setCurrentTenantStats] = useState<TenantStats | null>(null);

  useEffect(() => {
    async function fetchData() {
      if (!tenantId) {
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      try {
        const [tenantsData, statsData] = await Promise.all([
          adminService.getTenants(),
          adminService.getTenantStats(tenantId),
        ]);
        setTenants(tenantsData);
        setCurrentTenantStats(statsData);
      } catch (error) {
        console.error("Failed to fetch organizations:", error);
      } finally {
        setIsLoading(false);
      }
    }

    fetchData();
  }, [tenantId]);

  const formatDate = (dateString: string) => {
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
      const [tenantsData, statsData] = await Promise.all([
        adminService.getTenants(),
        adminService.getTenantStats(tenantId),
      ]);
      setTenants(tenantsData);
      setCurrentTenantStats(statsData);
    } catch (error) {
      console.error("Failed to refresh organizations:", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <ProtectedRoute allowedRoles={[ROLES.ADMIN]}>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-secondary-900">Organization Management</h1>
            <p className="text-secondary-600">
              Manage tenants and organizational settings.
            </p>
          </div>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" onClick={handleRefresh} disabled={isLoading}>
              <ArrowPathIcon className={`mr-1 h-4 w-4 ${isLoading ? "animate-spin" : ""}`} />
              Refresh
            </Button>
            <Button variant="primary" size="sm" disabled>
              <PlusIcon className="mr-1 h-4 w-4" />
              Add Tenant
            </Button>
          </div>
        </div>

        {currentTenantStats && (
          <Card>
            <CardHeader>
              <CardTitle>Current Tenant Overview</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 gap-4 md:grid-cols-5">
                <div className="rounded-lg bg-blue-50 p-4 text-center">
                  <p className="text-2xl font-bold text-blue-700">
                    {currentTenantStats.total_users}
                  </p>
                  <p className="text-sm text-blue-600">Total Users</p>
                </div>
                <div className="rounded-lg bg-green-50 p-4 text-center">
                  <p className="text-2xl font-bold text-green-700">
                    {currentTenantStats.active_users}
                  </p>
                  <p className="text-sm text-green-600">Active Users</p>
                </div>
                <div className="rounded-lg bg-purple-50 p-4 text-center">
                  <p className="text-2xl font-bold text-purple-700">
                    {currentTenantStats.total_courses}
                  </p>
                  <p className="text-sm text-purple-600">Courses</p>
                </div>
                <div className="rounded-lg bg-indigo-50 p-4 text-center">
                  <p className="text-2xl font-bold text-indigo-700">
                    {currentTenantStats.total_learning_paths}
                  </p>
                  <p className="text-sm text-indigo-600">Learning Paths</p>
                </div>
                <div className="rounded-lg bg-orange-50 p-4 text-center">
                  <p className="text-2xl font-bold text-orange-700">
                    {currentTenantStats.total_documents}
                  </p>
                  <p className="text-sm text-orange-600">Documents</p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <BuildingOfficeIcon className="h-5 w-5" />
              All Organizations ({tenants.length})
            </CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading && (
              <div className="space-y-4">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="rounded-lg border border-secondary-200 p-4">
                    <Skeleton className="h-5 w-48" />
                    <Skeleton className="mt-2 h-4 w-32" />
                  </div>
                ))}
              </div>
            )}

            {!isLoading && tenants.length === 0 && (
              <div className="flex flex-col items-center justify-center py-12 text-center">
                <div className="rounded-full bg-secondary-100 p-4">
                  <BuildingOfficeIcon className="h-8 w-8 text-secondary-400" />
                </div>
                <p className="mt-3 font-medium text-secondary-900">No Organizations Found</p>
                <p className="mt-1 text-sm text-secondary-500">
                  Organization/tenant management API is pending implementation.
                </p>
                <p className="mt-2 text-xs text-secondary-400">
                  See docs/MISSING_APIS_PHASE_7_5.md for details.
                </p>
              </div>
            )}

            {!isLoading && tenants.length > 0 && (
              <div className="space-y-3">
                {tenants.map((tenant) => (
                  <div
                    key={tenant.id}
                    className="rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors"
                  >
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="font-medium text-secondary-900">{tenant.name}</p>
                        <p className="text-sm text-secondary-500">ID: {tenant.id}</p>
                      </div>
                      <Badge variant={tenant.is_active ? "success" : "warning"}>
                        {tenant.is_active ? "Active" : "Inactive"}
                      </Badge>
                    </div>
                    {tenant.description && (
                      <p className="mt-2 text-sm text-secondary-600">{tenant.description}</p>
                    )}
                    <div className="mt-3 flex items-center justify-between text-sm text-secondary-500">
                      <span>Created: {formatDate(tenant.created_at)}</span>
                      <span>Updated: {formatDate(tenant.updated_at)}</span>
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
