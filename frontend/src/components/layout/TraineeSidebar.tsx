"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import { ROUTES } from "@/lib/constants";
import {
  HomeIcon,
  BookOpenIcon,
  ClipboardDocumentCheckIcon,
  DocumentTextIcon,
  ChatBubbleLeftRightIcon,
  ChartBarIcon,
} from "@heroicons/react/24/outline";

const navigation = [
  { name: "Dashboard", href: ROUTES.TRAINEE.DASHBOARD, icon: HomeIcon },
  { name: "My Courses", href: ROUTES.TRAINEE.COURSES, icon: BookOpenIcon },
  { name: "Assessments", href: ROUTES.TRAINEE.ASSESSMENTS, icon: ClipboardDocumentCheckIcon },
  { name: "Assignments", href: ROUTES.TRAINEE.ASSIGNMENTS, icon: DocumentTextIcon },
  { name: "AI Chat", href: ROUTES.CHAT, icon: ChatBubbleLeftRightIcon },
  { name: "My Progress", href: ROUTES.TRAINEE.PROGRESS, icon: ChartBarIcon },
];

export function TraineeSidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed left-0 top-16 z-40 h-[calc(100vh-4rem)] w-64 border-r border-secondary-200 bg-white">
      <nav className="flex h-full flex-col gap-1 p-4">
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
      </nav>
    </aside>
  );
}
