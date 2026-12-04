"use client";

import { useMemo } from "react";
import { Avatar } from "@/components/ui";
import { cn } from "@/lib/utils";
import type { ChatMessage as ChatMessageType } from "@/types/learning";

interface ChatMessageProps {
  message: ChatMessageType;
  userName?: string;
}

function formatTime(dateString: string): string {
  const date = new Date(dateString);
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function renderContent(content: string | undefined | null): React.ReactNode {
  if (!content) {
    return null;
  }

  const codeBlockRegex = /```(\w+)?\n([\s\S]*?)```/g;
  const inlineCodeRegex = /`([^`]+)`/g;
  let keyIndex = 0;

  const processedContent = content.replace(codeBlockRegex, (_, lang, code) => {
    return `__CODE_BLOCK_${keyIndex++}__${lang || ""}__${code}__END_BLOCK__`;
  });

  const segments = processedContent.split(/(__CODE_BLOCK_\d+__[\s\S]*?__END_BLOCK__)/);

  return segments.map((segment, idx) => {
    if (segment.startsWith("__CODE_BLOCK_")) {
      const blockMatch = segment.match(/__CODE_BLOCK_(\d+)__(\w*)__([\s\S]*)__END_BLOCK__/);
      if (blockMatch) {
        const [, , lang, code] = blockMatch;
        return (
          <pre
            key={`code-${idx}`}
            className="my-2 overflow-x-auto rounded-lg bg-secondary-900 p-4 text-sm"
          >
            {lang && (
              <div className="mb-2 text-xs text-secondary-400">{lang}</div>
            )}
            <code className="text-secondary-100">{code.trim()}</code>
          </pre>
        );
      }
    }

    const textParts = segment.split(inlineCodeRegex);
    return textParts.map((part, partIdx) => {
      if (partIdx % 2 === 1) {
        return (
          <code
            key={`inline-${idx}-${partIdx}`}
            className="rounded bg-secondary-100 px-1.5 py-0.5 text-sm font-mono text-secondary-800"
          >
            {part}
          </code>
        );
      }
      const lines = part.split("\n");
      return lines.map((line, lineIdx) => (
        <span key={`text-${idx}-${partIdx}-${lineIdx}`}>
          {line}
          {lineIdx < lines.length - 1 && <br />}
        </span>
      ));
    });
  });
}

export function ChatMessage({ message, userName }: ChatMessageProps) {
  const isUser = message.role === "user";

  const renderedContent = useMemo(
    () => renderContent(message.content),
    [message.content]
  );

  return (
    <div
      className={cn(
        "flex gap-3 px-4 py-3",
        isUser ? "flex-row-reverse" : "flex-row"
      )}
    >
      <div className="flex-shrink-0">
        <Avatar
          fallback={isUser ? userName || "You" : "AI"}
          size="sm"
          className={cn(
            isUser ? "bg-primary-100 text-primary-700" : "bg-secondary-100 text-secondary-700"
          )}
        />
      </div>
      <div
        className={cn(
          "flex max-w-[75%] flex-col gap-1",
          isUser ? "items-end" : "items-start"
        )}
      >
        <div
          className={cn(
            "rounded-2xl px-4 py-2",
            isUser
              ? "bg-primary-600 text-white"
              : "bg-secondary-100 text-secondary-900"
          )}
        >
          <div className="text-sm leading-relaxed whitespace-pre-wrap">
            {renderedContent}
          </div>
        </div>
        <span className="text-xs text-secondary-400">
          {formatTime(message.created_at)}
        </span>
      </div>
    </div>
  );
}
