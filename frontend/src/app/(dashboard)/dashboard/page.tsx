"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { Card, CardHeader, CardTitle, CardContent, Progress, Badge } from "@/components/ui";
import { useAuthStore } from "@/stores";
import { ROUTES, ROLES } from "@/lib/constants";
import {
  BookOpenIcon,
  ClipboardDocumentCheckIcon,
  ChatBubbleLeftRightIcon,
  TrophyIcon,
} from "@heroicons/react/24/outline";

const stats = [
  { name: "Active Courses", value: "3", icon: BookOpenIcon, color: "bg-blue-500" },
  { name: "Assessments Due", value: "2", icon: ClipboardDocumentCheckIcon, color: "bg-amber-500" },
  { name: "Chat Sessions", value: "12", icon: ChatBubbleLeftRightIcon, color: "bg-emerald-500" },
  { name: "Achievements", value: "8", icon: TrophyIcon, color: "bg-purple-500" },
];

const recentCourses = [
  { id: 1, title: "Introduction to Machine Learning", progress: 75, status: "In Progress" },
  { id: 2, title: "Python for Data Science", progress: 100, status: "Completed" },
  { id: 3, title: "Deep Learning Fundamentals", progress: 30, status: "In Progress" },
];

function getRoleDashboard(role: string | null): string {
  switch (role) {
    case ROLES.ADMIN:
      return ROUTES.ADMIN.DASHBOARD;
    case ROLES.MENTOR:
    case ROLES.INSTRUCTOR:
      return ROUTES.MENTOR.DASHBOARD;
    case ROLES.TRAINEE:
    default:
      return ROUTES.TRAINEE.DASHBOARD;
  }
}

export default function DashboardPage() {
  const router = useRouter();
  const { isLoading, getPrimaryRole } = useAuthStore();

  useEffect(() => {
    if (isLoading) return;
    const primaryRole = getPrimaryRole();
    router.replace(getRoleDashboard(primaryRole));
  }, [isLoading, getPrimaryRole, router]);
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-secondary-900">Dashboard</h1>
        <p className="text-secondary-600">Welcome back! Here&apos;s your learning overview.</p>
      </div>

      {/* Stats Grid */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => (
          <Card key={stat.name}>
            <CardContent className="flex items-center gap-4 p-6">
              <div className={`flex h-12 w-12 items-center justify-center rounded-lg ${stat.color}`}>
                <stat.icon className="h-6 w-6 text-white" />
              </div>
              <div>
                <p className="text-sm text-secondary-600">{stat.name}</p>
                <p className="text-2xl font-bold text-secondary-900">{stat.value}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Recent Courses */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Courses</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {recentCourses.map((course) => (
              <div
                key={course.id}
                className="flex items-center justify-between rounded-lg border border-secondary-200 p-4"
              >
                <div className="min-w-0 flex-1">
                  <h3 className="font-medium text-secondary-900">{course.title}</h3>
                  <div className="mt-2 flex items-center gap-4">
                    <Progress value={course.progress} size="sm" className="max-w-xs" />
                    <span className="text-sm text-secondary-600">{course.progress}%</span>
                  </div>
                </div>
                <Badge variant={course.status === "Completed" ? "success" : "info"}>
                  {course.status}
                </Badge>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Quick Actions */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <Card className="cursor-pointer transition-shadow hover:shadow-md">
          <CardContent className="flex items-center gap-4 p-6">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary-100">
              <BookOpenIcon className="h-5 w-5 text-primary-600" />
            </div>
            <div>
              <h3 className="font-medium text-secondary-900">Browse Courses</h3>
              <p className="text-sm text-secondary-600">Explore available learning paths</p>
            </div>
          </CardContent>
        </Card>

        <Card className="cursor-pointer transition-shadow hover:shadow-md">
          <CardContent className="flex items-center gap-4 p-6">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-100">
              <ChatBubbleLeftRightIcon className="h-5 w-5 text-emerald-600" />
            </div>
            <div>
              <h3 className="font-medium text-secondary-900">AI Assistant</h3>
              <p className="text-sm text-secondary-600">Get help with your learning</p>
            </div>
          </CardContent>
        </Card>

        <Card className="cursor-pointer transition-shadow hover:shadow-md">
          <CardContent className="flex items-center gap-4 p-6">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-amber-100">
              <ClipboardDocumentCheckIcon className="h-5 w-5 text-amber-600" />
            </div>
            <div>
              <h3 className="font-medium text-secondary-900">Take Assessment</h3>
              <p className="text-sm text-secondary-600">Test your knowledge</p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
