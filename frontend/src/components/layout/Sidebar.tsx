"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  HomeIcon,
  BookOpenIcon,
  ClipboardDocumentCheckIcon,
  DocumentTextIcon,
  ChatBubbleLeftRightIcon,
  ChartBarIcon,
  UsersIcon,
  Cog6ToothIcon,
  ArrowRightOnRectangleIcon,
  FolderIcon,
  AcademicCapIcon,
  BuildingOfficeIcon,
  UserGroupIcon,
  UserCircleIcon,
} from "@heroicons/react/24/outline";
import { cn } from "@/lib/utils";
import { ROUTES, ROLES } from "@/lib/constants";
import { Avatar } from "@/components/ui";

interface NavItem {
  name: string;
  href: string;
  icon: React.ComponentType<{ className?: string }>;
}

interface SidebarProps {
  userRole: string;
  userName: string;
  userEmail?: string;
  onLogout?: () => void;
}

const traineeNav: NavItem[] = [
  { name: "Dashboard", href: ROUTES.TRAINEE.DASHBOARD, icon: HomeIcon },
  { name: "My Courses", href: ROUTES.TRAINEE.COURSES, icon: BookOpenIcon },
  { name: "Assessments", href: ROUTES.TRAINEE.ASSESSMENTS, icon: ClipboardDocumentCheckIcon },
  { name: "Assignments", href: ROUTES.TRAINEE.ASSIGNMENTS, icon: DocumentTextIcon },
  { name: "AI Chat", href: ROUTES.CHAT, icon: ChatBubbleLeftRightIcon },
  { name: "My Progress", href: ROUTES.TRAINEE.PROGRESS, icon: ChartBarIcon },
];

const mentorNav: NavItem[] = [
  { name: "Dashboard", href: ROUTES.MENTOR.DASHBOARD, icon: HomeIcon },
  { name: "My Trainees", href: ROUTES.MENTOR.TRAINEES, icon: UsersIcon },
  { name: "Assignments", href: ROUTES.MENTOR.ASSIGNMENTS, icon: DocumentTextIcon },
  { name: "Progress", href: ROUTES.MENTOR.PROGRESS, icon: ChartBarIcon },
  { name: "AI Chat", href: ROUTES.CHAT, icon: ChatBubbleLeftRightIcon },
  { name: "Feedback", href: ROUTES.MENTOR.FEEDBACK, icon: ChatBubbleLeftRightIcon },
];

const adminNav: NavItem[] = [
  { name: "Dashboard", href: ROUTES.ADMIN.DASHBOARD, icon: HomeIcon },
  { name: "Users", href: ROUTES.ADMIN.USERS, icon: UsersIcon },
  { name: "Organizations", href: ROUTES.ADMIN.ORGANIZATIONS, icon: BuildingOfficeIcon },
  { name: "Learning Paths", href: ROUTES.ADMIN.LEARNING_PATHS, icon: AcademicCapIcon },
  { name: "Courses", href: ROUTES.ADMIN.COURSES, icon: BookOpenIcon },
  { name: "Mentors", href: ROUTES.ADMIN.MENTORS, icon: UserGroupIcon },
  { name: "Documents", href: ROUTES.ADMIN.DOCUMENTS, icon: FolderIcon },
  { name: "AI Chat", href: ROUTES.CHAT, icon: ChatBubbleLeftRightIcon },
  { name: "Analytics", href: ROUTES.ADMIN.ANALYTICS, icon: ChartBarIcon },
];

function getNavItems(role: string): NavItem[] {
  switch (role) {
    case ROLES.ADMIN:
      return adminNav;
    case ROLES.MENTOR:
    case ROLES.INSTRUCTOR:
      return mentorNav;
    default:
      return traineeNav;
  }
}

function getRoleLabel(role: string): string {
  switch (role) {
    case ROLES.ADMIN:
      return "Administrator";
    case ROLES.MENTOR:
    case ROLES.INSTRUCTOR:
      return "Mentor";
    default:
      return "Trainee";
  }
}

export function Sidebar({ userRole, userName, onLogout }: SidebarProps) {
  const pathname = usePathname();
  const navItems = getNavItems(userRole);

  return (
    <aside className="flex h-full w-64 flex-col border-r border-secondary-200 bg-white">
      <div className="flex h-16 items-center border-b border-secondary-200 px-6">
        <Link href="/" className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-600">
            <AcademicCapIcon className="h-5 w-5 text-white" />
          </div>
          <span className="text-lg font-semibold text-secondary-900">Academy</span>
        </Link>
      </div>

      <div className="flex flex-col gap-1 p-4">
        <div className="flex items-center gap-3 rounded-lg bg-secondary-50 p-3">
          <Avatar fallback={userName} size="md" />
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-medium text-secondary-900">{userName}</p>
            <p className="text-xs text-secondary-500">{getRoleLabel(userRole)}</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-2">
        {navItems.map((item) => {
          const isActive = pathname === item.href || pathname.startsWith(item.href + "/");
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

      <div className="border-t border-secondary-200 p-3">
        <Link
          href="/profile"
          className="flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-secondary-600 transition-colors hover:bg-secondary-50 hover:text-secondary-900"
        >
          <UserCircleIcon className="h-5 w-5 text-secondary-400" />
          My Profile
        </Link>
        <Link
          href="/settings"
          className="flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-secondary-600 transition-colors hover:bg-secondary-50 hover:text-secondary-900"
        >
          <Cog6ToothIcon className="h-5 w-5 text-secondary-400" />
          Settings
        </Link>
        <button
          onClick={onLogout}
          className="flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-secondary-600 transition-colors hover:bg-red-50 hover:text-red-600"
        >
          <ArrowRightOnRectangleIcon className="h-5 w-5 text-secondary-400" />
          Log out
        </button>
      </div>
    </aside>
  );
}
