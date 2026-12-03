"use client";

import { Card, CardHeader, CardTitle, CardContent, Button, Badge, Skeleton } from "@/components/ui";
import { DocumentTextIcon, CloudArrowUpIcon } from "@heroicons/react/24/outline";
import Link from "next/link";
import { ROUTES } from "@/lib/constants";
import type { AdminDocument, DocumentStats } from "@/types/admin";

interface DocumentManagementSectionProps {
  documents: AdminDocument[];
  stats: DocumentStats;
  isLoading: boolean;
}

export function DocumentManagementSection({
  documents,
  stats,
  isLoading,
}: DocumentManagementSectionProps) {
  const displayDocs = documents.slice(0, 5);

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return "0 B";
    const k = 1024;
    const sizes = ["B", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + " " + sizes[i];
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  };

  if (isLoading) {
    return (
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <DocumentTextIcon className="h-5 w-5" />
            Document & Knowledge Management
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="mb-4 grid grid-cols-2 gap-4 md:grid-cols-4">
            {[1, 2, 3, 4].map((i) => (
              <Skeleton key={i} className="h-16 w-full rounded-lg" />
            ))}
          </div>
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="rounded-lg border border-secondary-200 p-4">
                <Skeleton className="h-5 w-64" />
                <Skeleton className="mt-2 h-4 w-32" />
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="mb-8">
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle className="flex items-center gap-2">
          <DocumentTextIcon className="h-5 w-5" />
          Document & Knowledge Management
        </CardTitle>
        <div className="flex gap-2">
          <Link href={ROUTES.ADMIN.DOCUMENTS}>
            <Button variant="outline" size="sm">View All Documents</Button>
          </Link>
          <Button variant="primary" size="sm" disabled>
            <CloudArrowUpIcon className="mr-1 h-4 w-4" />
            Upload
          </Button>
        </div>
      </CardHeader>
      <CardContent>
        <div className="mb-4 grid grid-cols-2 gap-4 md:grid-cols-4">
          <div className="rounded-lg bg-blue-50 p-3 text-center">
            <p className="text-lg font-bold text-blue-700">{stats.total_documents}</p>
            <p className="text-xs text-blue-600">Total Documents</p>
          </div>
          <div className="rounded-lg bg-green-50 p-3 text-center">
            <p className="text-lg font-bold text-green-700">{stats.processed_documents}</p>
            <p className="text-xs text-green-600">Processed</p>
          </div>
          <div className="rounded-lg bg-yellow-50 p-3 text-center">
            <p className="text-lg font-bold text-yellow-700">{stats.pending_documents}</p>
            <p className="text-xs text-yellow-600">Pending</p>
          </div>
          <div className="rounded-lg bg-purple-50 p-3 text-center">
            <p className="text-lg font-bold text-purple-700">{stats.total_chunks}</p>
            <p className="text-xs text-purple-600">Total Chunks</p>
          </div>
        </div>

        {displayDocs.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center">
            <div className="rounded-full bg-secondary-100 p-4">
              <DocumentTextIcon className="h-8 w-8 text-secondary-400" />
            </div>
            <p className="mt-3 font-medium text-secondary-900">No Documents</p>
            <p className="mt-1 text-sm text-secondary-500">
              No documents have been uploaded yet.
            </p>
          </div>
        )}

        {displayDocs.length > 0 && (
          <div className="space-y-3">
            {displayDocs.map((doc) => (
              <div
                key={doc.id}
                className="rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50"
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-3">
                    <div className="rounded-lg bg-secondary-100 p-2">
                      <DocumentTextIcon className="h-6 w-6 text-secondary-600" />
                    </div>
                    <div>
                      <p className="font-medium text-secondary-900">{doc.title}</p>
                      <p className="text-sm text-secondary-500">
                        {doc.file_name} • {formatFileSize(doc.file_size)}
                      </p>
                    </div>
                  </div>
                  <Badge variant={doc.is_processed ? "success" : "warning"}>
                    {doc.is_processed ? "Processed" : "Pending"}
                  </Badge>
                </div>
                <div className="mt-3 flex items-center justify-between text-sm text-secondary-500">
                  <span>Uploaded: {formatDate(doc.created_at)}</span>
                  <span>{doc.chunk_count} chunks</span>
                </div>
              </div>
            ))}
          </div>
        )}

        {documents.length > 5 && (
          <div className="mt-4 text-center">
            <Link href={ROUTES.ADMIN.DOCUMENTS}>
              <Button variant="ghost" size="sm">
                View all {documents.length} documents
              </Button>
            </Link>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
