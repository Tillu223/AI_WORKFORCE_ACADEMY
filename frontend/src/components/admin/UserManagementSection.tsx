"use client";

import { Card, CardHeader, CardTitle, CardContent, Button, Badge, Skeleton } from "@/components/ui";
import { UsersIcon, MagnifyingGlassIcon } from "@heroicons/react/24/outline";
import Link from "next/link";
import { ROUTES } from "@/lib/constants";
import type { AdminUser } from "@/types/admin";

interface UserManagementSectionProps {
  users: AdminUser[];
  isLoading: boolean;
  searchTerm: string;
  onSearchChange: (value: string) => void;
}

export function UserManagementSection({
  users,
  isLoading,
  searchTerm,
  onSearchChange,
}: UserManagementSectionProps) {
  const filteredUsers = users.filter(
    (user) =>
      user.full_name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      user.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
      user.username.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const displayUsers = filteredUsers.slice(0, 5);

  const formatDate = (dateString: string | null) => {
    if (!dateString) return "Never";
    return new Date(dateString).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  };

  const getRoleBadgeColor = (roleName: string): "default" | "success" | "warning" | "info" | "error" => {
    switch (roleName.toLowerCase()) {
      case "admin":
        return "error";
      case "mentor":
        return "warning";
      case "instructor":
        return "info";
      case "trainee":
        return "success";
      default:
        return "default";
    }
  };

  return (
    <Card className="mb-8">
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <UsersIcon className="h-5 w-5" />
          User Management
        </CardTitle>
        <Link href={ROUTES.ADMIN.USERS}>
          <Button variant="outline" size="sm">View All Users</Button>
        </Link>
      </CardHeader>
      <CardContent>
        <div className="mb-4">
          <div className="relative">
            <MagnifyingGlassIcon className="absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-secondary-400" />
            <input
              type="text"
              placeholder="Search users by name, email, or username..."
              value={searchTerm}
              onChange={(e) => onSearchChange(e.target.value)}
              className="w-full rounded-lg border border-secondary-300 py-2 pl-10 pr-4 focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500"
            />
          </div>
        </div>

        {isLoading && (
          <div className="space-y-3">
            {[1, 2, 3, 4, 5].map((i) => (
              <div key={i} className="flex items-center justify-between rounded-lg border border-secondary-200 p-3">
                <div className="flex items-center gap-3">
                  <Skeleton className="h-10 w-10 rounded-full" />
                  <div>
                    <Skeleton className="h-4 w-32" />
                    <Skeleton className="mt-1 h-3 w-48" />
                  </div>
                </div>
                <Skeleton className="h-6 w-16" />
              </div>
            ))}
          </div>
        )}

        {!isLoading && displayUsers.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-4">
              <UsersIcon className="h-8 w-8 text-secondary-400" />
            </div>
            <p className="mt-3 font-medium text-secondary-900">No Users Found</p>
            <p className="mt-1 text-sm text-secondary-500">
              {searchTerm
                ? "No users match your search criteria."
                : "No users are registered in the system yet."}
            </p>
          </div>
        )}

        {!isLoading && displayUsers.length > 0 && (
          <div className="space-y-3">
            {displayUsers.map((user) => (
              <div
                key={user.id}
                className="flex items-center justify-between rounded-lg border border-secondary-200 p-3 hover:bg-secondary-50"
              >
                <div className="flex items-center gap-3">
                  <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary-100 text-primary-700 font-medium">
                    {user.full_name?.[0]?.toUpperCase() || user.username[0]?.toUpperCase() || "U"}
                  </div>
                  <div>
                    <p className="font-medium text-secondary-900">{user.full_name || user.username}</p>
                    <p className="text-sm text-secondary-500">{user.email}</p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {user.roles?.slice(0, 2).map((role) => (
                    <Badge key={role.id} variant={getRoleBadgeColor(role.name)}>
                      {role.name}
                    </Badge>
                  ))}
                  <Badge variant={user.is_active ? "success" : "default"}>
                    {user.is_active ? "Active" : "Inactive"}
                  </Badge>
                  <span className="text-xs text-secondary-400 ml-2">
                    Last login: {formatDate(user.last_login)}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}

        {!isLoading && filteredUsers.length > 5 && (
          <div className="mt-4 text-center">
            <Link href={ROUTES.ADMIN.USERS}>
              <Button variant="ghost" size="sm">
                View all {filteredUsers.length} users
              </Button>
            </Link>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
