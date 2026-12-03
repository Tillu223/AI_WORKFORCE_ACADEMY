"use client";

import { Bars3Icon, BellIcon, MagnifyingGlassIcon } from "@heroicons/react/24/outline";
import { Avatar } from "@/components/ui";

interface HeaderProps {
  userName: string;
  onMenuClick?: () => void;
}

export function Header({ userName, onMenuClick }: HeaderProps) {
  return (
    <header className="flex h-16 items-center justify-between border-b border-secondary-200 bg-white px-4 lg:px-6">
      <div className="flex items-center gap-4">
        <button
          onClick={onMenuClick}
          className="rounded-lg p-2 text-secondary-500 hover:bg-secondary-100 lg:hidden"
          aria-label="Toggle menu"
        >
          <Bars3Icon className="h-6 w-6" />
        </button>

        <div className="hidden items-center gap-2 rounded-lg bg-secondary-50 px-3 py-2 sm:flex">
          <MagnifyingGlassIcon className="h-5 w-5 text-secondary-400" />
          <input
            type="text"
            placeholder="Search..."
            className="w-64 bg-transparent text-sm text-secondary-900 placeholder:text-secondary-400 focus:outline-none"
          />
        </div>
      </div>

      <div className="flex items-center gap-4">
        <button
          className="relative rounded-lg p-2 text-secondary-500 hover:bg-secondary-100"
          aria-label="Notifications"
        >
          <BellIcon className="h-6 w-6" />
          <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-red-500" />
        </button>

        <div className="flex items-center gap-3">
          <Avatar fallback={userName} size="sm" />
          <span className="hidden text-sm font-medium text-secondary-700 md:block">{userName}</span>
        </div>
      </div>
    </header>
  );
}
