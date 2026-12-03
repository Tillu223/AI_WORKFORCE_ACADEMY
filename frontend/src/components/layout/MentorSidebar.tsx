"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import { ROUTES } from "@/lib/constants";
import {
  HomeIcon,
  UserGroupIcon,
  ClipboardDocumentCheckIcon,
  ChartBarIcon,
  ChatBubbleLeftEllipsisIcon,
  QuestionMarkCircleIcon,
  UserIcon,
  Cog6ToothIcon,
} from "@heroicons/react/24/outline";

const navigation = [
  { name: "Dashboard", href: ROUTES.MENTOR.DASHBOARD, icon: HomeIcon },
  { name: "My Trainees", href: ROUTES.MENTOR.TRAINEES, icon: UserGroupIcon },
  { name: "Assignment Reviews", href: ROUTES.MENTOR.ASSIGNMENTS, icon: ClipboardDocumentCheckIcon },
  { name: "Progress Monitoring", href: ROUTES.MENTOR.PROGRESS, icon: ChartBarIcon },
  { name: "Feedback", href: ROUTES.MENTOR.FEEDBACK, icon: ChatBubbleLeftEllipsisIcon },
  { name: "Support Requests", href: ROUTES.MENTOR.SUPPORT, icon: QuestionMarkCircleIcon },
];

const secondaryNavigation = [
  { name: "Profile", href: ROUTES.MENTOR.PROFILE, icon: UserIcon },
  { name: "Settings", href: ROUTES.MENTOR.SETTINGS, icon: Cog6ToothIcon },
];

export function MentorSidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed left-0 top-16 z-40 h-[calc(100vh-4rem)] w-64 border-r border-secondary-200 bg-white">
      <nav className="flex h-full flex-col p-4">
        <div className="flex-1 space-y-1">
          {navigation.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.name}
                href={item.href}
                className={cn(
                  "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                  isActive
                    ? "bg-primary-50 text-primary-700"
                    : "text-secondary-600 hover:bg-secondary-50 hover:text-secondary-900"
                )}
              >
                <item.icon className={cn("h-5 w-5", isActive ? "text-primary-600" : "text-secondary-400")} />
                {item.name}
              </Link>
            );
          })}
        </div>

        <div className="border-t border-secondary-200 pt-4 space-y-1">
          {secondaryNavigation.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.name}
                href={item.href}
                className={cn(
                  "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                  isActive
                    ? "bg-primary-50 text-primary-700"
                    : "text-secondary-600 hover:bg-secondary-50 hover:text-secondary-900"
                )}
              >
                <item.icon className={cn("h-5 w-5", isActive ? "text-primary-600" : "text-secondary-400")} />
                {item.name}
              </Link>
            );
          })}
        </div>
      </nav>
    </aside>
  );
}
