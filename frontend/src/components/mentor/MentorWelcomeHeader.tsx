"use client";

import { useAuthStore } from "@/stores";
import { Skeleton } from "@/components/ui";

interface MentorWelcomeHeaderProps {
  isLoading: boolean;
}

export function MentorWelcomeHeader({ isLoading }: MentorWelcomeHeaderProps) {
  const { user } = useAuthStore();

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return "Good morning";
    if (hour < 18) return "Good afternoon";
    return "Good evening";
  };

  const firstName = user?.full_name?.split(" ")[0] || "Mentor";

  if (isLoading) {
    return (
      <div className="rounded-xl bg-gradient-to-r from-primary-600 to-primary-800 p-6 text-white">
        <Skeleton className="h-8 w-64 bg-white/20" />
        <Skeleton className="mt-2 h-5 w-96 bg-white/20" />
      </div>
    );
  }

  return (
    <div className="rounded-xl bg-gradient-to-r from-primary-600 to-primary-800 p-6 text-white">
      <h1 className="text-2xl font-bold">
        {getGreeting()}, {firstName}!
      </h1>
      <p className="mt-1 text-primary-100">
        Welcome to your mentor dashboard. Help your trainees succeed on their learning journey.
      </p>
    </div>
  );
}
