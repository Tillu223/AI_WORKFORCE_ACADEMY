"use client";

import { useAuthStore } from "@/stores";
import { Progress } from "@/components/ui";

interface WelcomeHeaderProps {
  overallProgress?: number;
  isLoading?: boolean;
}

export function WelcomeHeader({ overallProgress = 0, isLoading }: WelcomeHeaderProps) {
  const { user } = useAuthStore();
  const firstName = user?.full_name?.split(" ")[0] || "Learner";

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return "Good morning";
    if (hour < 18) return "Good afternoon";
    return "Good evening";
  };

  if (isLoading) {
    return (
      <div className="rounded-xl bg-gradient-to-r from-primary-600 to-primary-700 p-6 text-white animate-pulse">
        <div className="h-8 w-48 bg-white/20 rounded mb-2" />
        <div className="h-5 w-72 bg-white/20 rounded" />
      </div>
    );
  }

  return (
    <div className="rounded-xl bg-gradient-to-r from-primary-600 to-primary-700 p-6 text-white">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">
            {getGreeting()}, {firstName}!
          </h1>
          <p className="mt-1 text-primary-100">
            Continue your learning journey. You&apos;re making great progress!
          </p>
        </div>
        <div className="flex flex-col items-start md:items-end gap-2">
          <span className="text-sm text-primary-100">Overall Progress</span>
          <div className="flex items-center gap-3">
            <Progress
              value={overallProgress}
              size="lg"
              className="w-32 [&>div]:bg-white/30 [&>div>div]:bg-white"
            />
            <span className="text-lg font-bold">{overallProgress}%</span>
          </div>
        </div>
      </div>
    </div>
  );
}
