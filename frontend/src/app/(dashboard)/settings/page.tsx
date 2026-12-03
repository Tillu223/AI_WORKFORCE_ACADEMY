"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/stores";
import { userService } from "@/services/userService";
import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
  CardDescription,
  Button,
  Input,
} from "@/components/ui";
import {
  Cog6ToothIcon,
  KeyIcon,
  BellIcon,
  ShieldCheckIcon,
  ArrowRightOnRectangleIcon,
  ExclamationTriangleIcon,
} from "@heroicons/react/24/outline";
import type { PasswordChangeRequest } from "@/types";

export default function SettingsPage() {
  const router = useRouter();
  const { user, logout } = useAuthStore();
  const [activeTab, setActiveTab] = useState<"security" | "notifications" | "account">("security");

  const [passwordForm, setPasswordForm] = useState<PasswordChangeRequest>({
    current_password: "",
    new_password: "",
    confirm_password: "",
  });
  const [passwordError, setPasswordError] = useState<string | null>(null);
  const [passwordSuccess, setPasswordSuccess] = useState<string | null>(null);
  const [isChangingPassword, setIsChangingPassword] = useState(false);

  const [notificationSettings, setNotificationSettings] = useState({
    email_notifications: true,
    assignment_reminders: true,
    course_updates: true,
    mentor_messages: true,
  });

  const handlePasswordChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setPasswordForm((prev) => ({ ...prev, [name]: value }));
    setPasswordError(null);
  };

  const validatePassword = (): boolean => {
    if (passwordForm.new_password.length < 8) {
      setPasswordError("New password must be at least 8 characters");
      return false;
    }
    if (passwordForm.new_password !== passwordForm.confirm_password) {
      setPasswordError("Passwords do not match");
      return false;
    }
    if (passwordForm.current_password === passwordForm.new_password) {
      setPasswordError("New password must be different from current password");
      return false;
    }
    return true;
  };

  const handleSubmitPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setPasswordError(null);
    setPasswordSuccess(null);

    if (!validatePassword()) return;

    setIsChangingPassword(true);
    try {
      await userService.changePassword(passwordForm);
      setPasswordSuccess("Password changed successfully");
      setPasswordForm({ current_password: "", new_password: "", confirm_password: "" });
    } catch (err) {
      if (err instanceof Error) {
        setPasswordError(err.message);
      } else {
        setPasswordError("Failed to change password. Please try again.");
      }
    } finally {
      setIsChangingPassword(false);
    }
  };

  const handleNotificationChange = (key: keyof typeof notificationSettings) => {
    setNotificationSettings((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const handleLogout = async () => {
    await logout();
    router.push("/login");
  };

  const tabs = [
    { id: "security" as const, label: "Security", icon: ShieldCheckIcon },
    { id: "notifications" as const, label: "Notifications", icon: BellIcon },
    { id: "account" as const, label: "Account", icon: Cog6ToothIcon },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-secondary-900">Account Settings</h1>
        <p className="text-secondary-600">Manage your account preferences and security settings.</p>
      </div>

      <div className="flex flex-col gap-6 lg:flex-row">
        <Card className="lg:w-64">
          <CardContent className="p-4">
            <nav className="space-y-1">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex w-full items-center gap-2 rounded-md px-3 py-2 text-sm font-medium transition-colors ${
                    activeTab === tab.id
                      ? "bg-primary-100 text-primary-700"
                      : "text-secondary-600 hover:bg-secondary-100"
                  }`}
                >
                  <tab.icon className="h-5 w-5" />
                  {tab.label}
                </button>
              ))}
            </nav>
          </CardContent>
        </Card>

        <div className="flex-1 space-y-6">
          {activeTab === "security" && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <KeyIcon className="h-5 w-5" />
                  Change Password
                </CardTitle>
                <CardDescription>
                  Update your password to keep your account secure.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="mb-4 rounded-lg border border-yellow-200 bg-yellow-50 p-3 text-sm text-yellow-700">
                  <div className="flex items-start gap-2">
                    <ExclamationTriangleIcon className="h-5 w-5 flex-shrink-0" />
                    <p>
                      Password change functionality is pending backend implementation.
                      See docs/MISSING_APIS_PHASE_7_6.md for details.
                    </p>
                  </div>
                </div>

                {passwordError && (
                  <div className="mb-4 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
                    {passwordError}
                  </div>
                )}

                {passwordSuccess && (
                  <div className="mb-4 rounded-lg border border-green-200 bg-green-50 p-3 text-sm text-green-700">
                    {passwordSuccess}
                  </div>
                )}

                <form onSubmit={handleSubmitPassword} className="space-y-4">
                  <div>
                    <label
                      htmlFor="current_password"
                      className="block text-sm font-medium text-secondary-700"
                    >
                      Current Password
                    </label>
                    <Input
                      id="current_password"
                      name="current_password"
                      type="password"
                      value={passwordForm.current_password}
                      onChange={handlePasswordChange}
                      className="mt-1"
                      required
                    />
                  </div>

                  <div>
                    <label
                      htmlFor="new_password"
                      className="block text-sm font-medium text-secondary-700"
                    >
                      New Password
                    </label>
                    <Input
                      id="new_password"
                      name="new_password"
                      type="password"
                      value={passwordForm.new_password}
                      onChange={handlePasswordChange}
                      className="mt-1"
                      required
                      minLength={8}
                    />
                    <p className="mt-1 text-xs text-secondary-500">
                      Must be at least 8 characters
                    </p>
                  </div>

                  <div>
                    <label
                      htmlFor="confirm_password"
                      className="block text-sm font-medium text-secondary-700"
                    >
                      Confirm New Password
                    </label>
                    <Input
                      id="confirm_password"
                      name="confirm_password"
                      type="password"
                      value={passwordForm.confirm_password}
                      onChange={handlePasswordChange}
                      className="mt-1"
                      required
                    />
                  </div>

                  <Button
                    type="submit"
                    variant="primary"
                    disabled={isChangingPassword}
                  >
                    {isChangingPassword ? "Changing Password..." : "Change Password"}
                  </Button>
                </form>
              </CardContent>
            </Card>
          )}

          {activeTab === "notifications" && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <BellIcon className="h-5 w-5" />
                  Notification Preferences
                </CardTitle>
                <CardDescription>
                  Choose what notifications you want to receive.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="mb-4 rounded-lg border border-yellow-200 bg-yellow-50 p-3 text-sm text-yellow-700">
                  <div className="flex items-start gap-2">
                    <ExclamationTriangleIcon className="h-5 w-5 flex-shrink-0" />
                    <p>
                      Notification preferences are stored locally. Backend API for
                      persisting preferences is pending implementation.
                    </p>
                  </div>
                </div>

                <div className="space-y-4">
                  {[
                    {
                      key: "email_notifications" as const,
                      label: "Email Notifications",
                      description: "Receive email updates about your account",
                    },
                    {
                      key: "assignment_reminders" as const,
                      label: "Assignment Reminders",
                      description: "Get notified about upcoming assignment deadlines",
                    },
                    {
                      key: "course_updates" as const,
                      label: "Course Updates",
                      description: "Receive notifications when courses are updated",
                    },
                    {
                      key: "mentor_messages" as const,
                      label: "Mentor Messages",
                      description: "Get notified when your mentor sends you a message",
                    },
                  ].map((setting) => (
                    <div
                      key={setting.key}
                      className="flex items-center justify-between rounded-lg border border-secondary-200 p-4"
                    >
                      <div>
                        <p className="font-medium text-secondary-900">{setting.label}</p>
                        <p className="text-sm text-secondary-500">{setting.description}</p>
                      </div>
                      <button
                        type="button"
                        role="switch"
                        aria-checked={notificationSettings[setting.key]}
                        onClick={() => handleNotificationChange(setting.key)}
                        className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 ${
                          notificationSettings[setting.key] ? "bg-primary-600" : "bg-secondary-200"
                        }`}
                      >
                        <span
                          className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
                            notificationSettings[setting.key] ? "translate-x-5" : "translate-x-0"
                          }`}
                        />
                      </button>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}

          {activeTab === "account" && (
            <>
              <Card>
                <CardHeader>
                  <CardTitle>Account Information</CardTitle>
                  <CardDescription>Your account details and status.</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid gap-4 sm:grid-cols-2">
                    <div>
                      <p className="text-sm font-medium text-secondary-500">Email</p>
                      <p className="text-secondary-900">{user?.email}</p>
                    </div>
                    <div>
                      <p className="text-sm font-medium text-secondary-500">Username</p>
                      <p className="text-secondary-900">@{user?.username}</p>
                    </div>
                    <div>
                      <p className="text-sm font-medium text-secondary-500">Account Status</p>
                      <p className="text-secondary-900">
                        {user?.is_active ? (
                          <span className="text-green-600">Active</span>
                        ) : (
                          <span className="text-red-600">Inactive</span>
                        )}
                      </p>
                    </div>
                    <div>
                      <p className="text-sm font-medium text-secondary-500">Verification</p>
                      <p className="text-secondary-900">
                        {user?.is_verified ? (
                          <span className="text-green-600">Verified</span>
                        ) : (
                          <span className="text-yellow-600">Pending</span>
                        )}
                      </p>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-red-600">
                    <ArrowRightOnRectangleIcon className="h-5 w-5" />
                    Sign Out
                  </CardTitle>
                  <CardDescription>
                    Sign out of your account on this device.
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <Button variant="outline" onClick={handleLogout}>
                    Sign Out
                  </Button>
                </CardContent>
              </Card>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
