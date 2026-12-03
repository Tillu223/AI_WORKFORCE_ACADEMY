"use client";

import { useEffect, useState, useCallback } from "react";
import { useAuthStore } from "@/stores";
import { userService } from "@/services/userService";
import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
  Button,
  Input,
  Skeleton,
  Badge,
} from "@/components/ui";
import {
  UserCircleIcon,
  PencilIcon,
  CheckIcon,
  XMarkIcon,
  EnvelopeIcon,
  BuildingOfficeIcon,
  CalendarIcon,
  ShieldCheckIcon,
} from "@heroicons/react/24/outline";
import type { ProfileUpdate } from "@/types";

export default function ProfilePage() {
  const { user, restoreSession } = useAuthStore();
  const [isLoading, setIsLoading] = useState(true);
  const [isEditing, setIsEditing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  const [formData, setFormData] = useState<ProfileUpdate>({
    full_name: "",
    bio: "",
    department: "",
  });

  const loadProfile = useCallback(async () => {
    setIsLoading(true);
    try {
      await restoreSession();
    } catch (err) {
      console.error("Failed to load profile:", err);
      setError("Failed to load profile data");
    } finally {
      setIsLoading(false);
    }
  }, [restoreSession]);

  useEffect(() => {
    loadProfile();
  }, [loadProfile]);

  useEffect(() => {
    if (user) {
      setFormData({
        full_name: user.full_name || "",
        bio: "",
        department: user.department || "",
      });
    }
  }, [user]);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSave = async () => {
    if (!user) return;

    setIsSaving(true);
    setError(null);
    setSuccessMessage(null);

    try {
      await userService.updateProfile(user.id, formData);
      await restoreSession();
      setIsEditing(false);
      setSuccessMessage("Profile updated successfully");
      setTimeout(() => setSuccessMessage(null), 3000);
    } catch (err) {
      console.error("Failed to update profile:", err);
      setError("Failed to update profile. Please try again.");
    } finally {
      setIsSaving(false);
    }
  };

  const handleCancel = () => {
    if (user) {
      setFormData({
        full_name: user.full_name || "",
        bio: "",
        department: user.department || "",
      });
    }
    setIsEditing(false);
    setError(null);
  };

  const formatDate = (dateString: string | undefined) => {
    if (!dateString) return "Never";
    return new Date(dateString).toLocaleDateString("en-US", {
      month: "long",
      day: "numeric",
      year: "numeric",
    });
  };

  const getRoleBadgeVariant = (role: string) => {
    switch (role.toLowerCase()) {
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

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center gap-4">
          <Skeleton className="h-24 w-24 rounded-full" />
          <div className="space-y-2">
            <Skeleton className="h-8 w-48" />
            <Skeleton className="h-4 w-32" />
          </div>
        </div>
        <Card>
          <CardContent className="p-6 space-y-4">
            {[1, 2, 3, 4].map((i) => (
              <Skeleton key={i} className="h-12 w-full" />
            ))}
          </CardContent>
        </Card>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="flex flex-col items-center justify-center py-12">
        <UserCircleIcon className="h-16 w-16 text-secondary-400" />
        <p className="mt-4 text-lg font-medium text-secondary-900">Profile Not Found</p>
        <p className="mt-1 text-secondary-500">Unable to load your profile information.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-secondary-900">My Profile</h1>
          <p className="text-secondary-600">View and manage your profile information.</p>
        </div>
        {!isEditing && (
          <Button variant="outline" size="sm" onClick={() => setIsEditing(true)}>
            <PencilIcon className="mr-1 h-4 w-4" />
            Edit Profile
          </Button>
        )}
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      {successMessage && (
        <div className="rounded-lg border border-green-200 bg-green-50 p-4 text-sm text-green-700">
          {successMessage}
        </div>
      )}

      <div className="flex flex-col gap-6 lg:flex-row">
        <Card className="lg:w-80">
          <CardContent className="p-6">
            <div className="flex flex-col items-center text-center">
              <div className="flex h-24 w-24 items-center justify-center rounded-full bg-primary-100 text-primary-700 text-3xl font-bold">
                {user.full_name?.[0]?.toUpperCase() || "U"}
              </div>
              <h2 className="mt-4 text-xl font-semibold text-secondary-900">{user.full_name}</h2>
              <p className="text-secondary-500">@{user.username}</p>
              <div className="mt-3 flex flex-wrap justify-center gap-2">
                {user.roles?.map((role) => (
                  <Badge key={role.id} variant={getRoleBadgeVariant(role.name)}>
                    {role.name.charAt(0).toUpperCase() + role.name.slice(1)}
                  </Badge>
                ))}
              </div>
              {user.is_verified && (
                <div className="mt-3 flex items-center gap-1 text-sm text-green-600">
                  <ShieldCheckIcon className="h-4 w-4" />
                  Verified Account
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        <Card className="flex-1">
          <CardHeader>
            <CardTitle>Profile Information</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label htmlFor="full_name" className="block text-sm font-medium text-secondary-700">
                Full Name
              </label>
              {isEditing ? (
                <Input
                  id="full_name"
                  name="full_name"
                  value={formData.full_name}
                  onChange={handleInputChange}
                  className="mt-1"
                />
              ) : (
                <p className="mt-1 text-secondary-900">{user.full_name}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-secondary-700">
                <EnvelopeIcon className="mr-1 inline h-4 w-4" />
                Email Address
              </label>
              <p className="mt-1 text-secondary-900">{user.email}</p>
              <p className="text-xs text-secondary-500">Email cannot be changed</p>
            </div>

            <div>
              <label className="block text-sm font-medium text-secondary-700">Username</label>
              <p className="mt-1 text-secondary-900">@{user.username}</p>
              <p className="text-xs text-secondary-500">Username cannot be changed</p>
            </div>

            <div>
              <label htmlFor="department" className="block text-sm font-medium text-secondary-700">
                <BuildingOfficeIcon className="mr-1 inline h-4 w-4" />
                Department
              </label>
              {isEditing ? (
                <Input
                  id="department"
                  name="department"
                  value={formData.department}
                  onChange={handleInputChange}
                  placeholder="Enter your department"
                  className="mt-1"
                />
              ) : (
                <p className="mt-1 text-secondary-900">{user.department || "Not specified"}</p>
              )}
            </div>

            <div>
              <label htmlFor="bio" className="block text-sm font-medium text-secondary-700">
                Bio
              </label>
              {isEditing ? (
                <textarea
                  id="bio"
                  name="bio"
                  value={formData.bio}
                  onChange={handleInputChange}
                  placeholder="Tell us about yourself"
                  rows={3}
                  className="mt-1 w-full rounded-md border border-secondary-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500"
                />
              ) : (
                <p className="mt-1 text-secondary-900">{formData.bio || "No bio added yet"}</p>
              )}
            </div>

            <div className="border-t border-secondary-200 pt-4">
              <div className="flex items-center gap-1 text-sm text-secondary-500">
                <CalendarIcon className="h-4 w-4" />
                Member since {formatDate(user.created_at)}
              </div>
              {user.last_login && (
                <p className="mt-1 text-sm text-secondary-500">
                  Last login: {formatDate(user.last_login)}
                </p>
              )}
            </div>

            {isEditing && (
              <div className="flex justify-end gap-2 pt-4">
                <Button variant="outline" size="sm" onClick={handleCancel} disabled={isSaving}>
                  <XMarkIcon className="mr-1 h-4 w-4" />
                  Cancel
                </Button>
                <Button variant="primary" size="sm" onClick={handleSave} disabled={isSaving}>
                  <CheckIcon className="mr-1 h-4 w-4" />
                  {isSaving ? "Saving..." : "Save Changes"}
                </Button>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
