"use client";

import { PlusIcon, ChatBubbleLeftIcon, TrashIcon } from "@heroicons/react/24/outline";
import { Button, Skeleton } from "@/components/ui";
import { cn } from "@/lib/utils";
import type { ChatSession } from "@/types/learning";

interface ChatSidebarProps {
  sessions: ChatSession[];
  currentSessionId: number | null;
  isLoading: boolean;
  onSelectSession: (sessionId: number) => void;
  onNewSession: () => void;
  onDeleteSession: (sessionId: number) => void;
}

function formatDate(dateString: string): string {
  const date = new Date(dateString);
  const now = new Date();
  const diff = now.getTime() - date.getTime();
  const days = Math.floor(diff / (1000 * 60 * 60 * 24));

  if (days === 0) {
    return "Today";
  } else if (days === 1) {
    return "Yesterday";
  } else if (days < 7) {
    return `${days} days ago`;
  } else {
    return date.toLocaleDateString();
  }
}

export function ChatSidebar({
  sessions,
  currentSessionId,
  isLoading,
  onSelectSession,
  onNewSession,
  onDeleteSession,
}: ChatSidebarProps) {
  return (
    <div className="flex h-full w-72 flex-col border-r border-secondary-200 bg-secondary-50">
      <div className="border-b border-secondary-200 p-4">
        <Button onClick={onNewSession} className="w-full justify-center gap-2">
          <PlusIcon className="h-5 w-5" aria-hidden="true" />
          New Chat
        </Button>
      </div>

      <div className="flex-1 overflow-y-auto p-2">
        {isLoading ? (
          <div className="space-y-2">
            {[...Array(5)].map((_, i) => (
              <Skeleton key={i} className="h-16 w-full rounded-lg" />
            ))}
          </div>
        ) : sessions.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <ChatBubbleLeftIcon className="mb-2 h-12 w-12 text-secondary-300" />
            <p className="text-sm text-secondary-500">No conversations yet</p>
            <p className="text-xs text-secondary-400">
              Start a new chat to begin
            </p>
          </div>
        ) : (
          <div className="space-y-1">
            {sessions.map((session) => (
              <div
                key={session.id}
                className={cn(
                  "group relative rounded-lg p-3 cursor-pointer transition-colors",
                  currentSessionId === session.id
                    ? "bg-primary-100 text-primary-900"
                    : "hover:bg-secondary-100 text-secondary-700"
                )}
                onClick={() => onSelectSession(session.id)}
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-medium">
                      {session.title || "New Chat"}
                    </p>
                    <p className="mt-0.5 text-xs text-secondary-500">
                      {formatDate(session.created_at)}
                    </p>
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onDeleteSession(session.id);
                    }}
                    className={cn(
                      "flex-shrink-0 rounded p-1 opacity-0 transition-opacity hover:bg-red-100 hover:text-red-600 group-hover:opacity-100",
                      currentSessionId === session.id && "opacity-100"
                    )}
                    title="Delete conversation"
                  >
                    <TrashIcon className="h-4 w-4" />
                  </button>
                </div>
                {session.total_messages > 0 && (
                  <p className="mt-1 text-xs text-secondary-400">
                    {session.total_messages} message{session.total_messages !== 1 ? "s" : ""}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
