"use client";

import { DocumentTextIcon } from "@heroicons/react/24/outline";

interface SourceDocumentsProps {
  sources: string[];
}

export function SourceDocuments({ sources }: SourceDocumentsProps) {
  if (!sources || sources.length === 0) {
    return null;
  }

  return (
    <div className="mt-3 rounded-lg border border-secondary-200 bg-secondary-50 p-3">
      <div className="mb-2 flex items-center gap-2 text-xs font-medium text-secondary-600">
        <DocumentTextIcon className="h-4 w-4" />
        <span>Sources from company documents</span>
      </div>
      <ul className="space-y-1">
        {sources.map((source, idx) => (
          <li
            key={idx}
            className="text-xs text-secondary-500 pl-6 relative before:content-['•'] before:absolute before:left-2 before:text-secondary-400"
          >
            {source}
          </li>
        ))}
      </ul>
    </div>
  );
}
