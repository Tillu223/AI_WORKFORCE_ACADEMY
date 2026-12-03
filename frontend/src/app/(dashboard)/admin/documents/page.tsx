"use client";

import { useEffect, useState, useMemo } from "react";
import { ProtectedRoute } from "@/components/auth";
import { ROLES } from "@/lib/constants";
import { useAuthStore } from "@/stores";
import { adminService } from "@/services/adminService";
import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
  Button,
  Badge,
  Skeleton,
  Input,
} from "@/components/ui";
import {
  DocumentTextIcon,
  MagnifyingGlassIcon,
  CloudArrowUpIcon,
  ArrowPathIcon,
  TrashIcon,
  ArrowPathRoundedSquareIcon,
} from "@heroicons/react/24/outline";
import type { AdminDocument, DocumentStats } from "@/types/admin";

export default function AdminDocumentsPage() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id;

  const [isLoading, setIsLoading] = useState(true);
  const [documents, setDocuments] = useState<AdminDocument[]>([]);
  const [stats, setStats] = useState<DocumentStats>({
    total_documents: 0,
    processed_documents: 0,
    pending_documents: 0,
    failed_documents: 0,
    total_chunks: 0,
    total_embeddings: 0,
  });
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("all");

  useEffect(() => {
    async function fetchData() {
      if (!tenantId) {
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      try {
        const [docsData, statsData] = await Promise.all([
          adminService.getDocuments(tenantId),
          adminService.getDocumentStats(tenantId),
        ]);
        setDocuments(docsData);
        setStats(statsData);
      } catch (error) {
        console.error("Failed to fetch documents:", error);
      } finally {
        setIsLoading(false);
      }
    }

    fetchData();
  }, [tenantId]);

  const filteredDocuments = useMemo(() => {
    return documents.filter((doc) => {
      const matchesSearch =
        searchTerm === "" ||
        doc.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
        doc.file_name.toLowerCase().includes(searchTerm.toLowerCase());

      const matchesStatus =
        statusFilter === "all" ||
        (statusFilter === "processed" && doc.is_processed) ||
        (statusFilter === "pending" && !doc.is_processed);

      return matchesSearch && matchesStatus;
    });
  }, [documents, searchTerm, statusFilter]);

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
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const handleRefresh = async () => {
    if (!tenantId) return;
    setIsLoading(true);
    try {
      const [docsData, statsData] = await Promise.all([
        adminService.getDocuments(tenantId),
        adminService.getDocumentStats(tenantId),
      ]);
      setDocuments(docsData);
      setStats(statsData);
    } catch (error) {
      console.error("Failed to refresh documents:", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <ProtectedRoute allowedRoles={[ROLES.ADMIN]}>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-secondary-900">Document Management</h1>
            <p className="text-secondary-600">
              Manage documents and knowledge base content.
            </p>
          </div>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" onClick={handleRefresh} disabled={isLoading}>
              <ArrowPathIcon className={`mr-1 h-4 w-4 ${isLoading ? "animate-spin" : ""}`} />
              Refresh
            </Button>
            <Button variant="primary" size="sm" disabled>
              <CloudArrowUpIcon className="mr-1 h-4 w-4" />
              Upload Document
            </Button>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4 md:grid-cols-5">
          <Card>
            <CardContent className="p-4 text-center">
              <p className="text-2xl font-bold text-blue-700">{stats.total_documents}</p>
              <p className="text-sm text-blue-600">Total Documents</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 text-center">
              <p className="text-2xl font-bold text-green-700">{stats.processed_documents}</p>
              <p className="text-sm text-green-600">Processed</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 text-center">
              <p className="text-2xl font-bold text-yellow-700">{stats.pending_documents}</p>
              <p className="text-sm text-yellow-600">Pending</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 text-center">
              <p className="text-2xl font-bold text-red-700">{stats.failed_documents}</p>
              <p className="text-sm text-red-600">Failed</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4 text-center">
              <p className="text-2xl font-bold text-purple-700">{stats.total_chunks}</p>
              <p className="text-sm text-purple-600">Total Chunks</p>
            </CardContent>
          </Card>
        </div>

        <Card>
          <CardHeader>
            <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
              <CardTitle className="flex items-center gap-2">
                <DocumentTextIcon className="h-5 w-5" />
                All Documents ({filteredDocuments.length})
              </CardTitle>
              <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
                <div className="relative">
                  <MagnifyingGlassIcon className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-secondary-400" />
                  <Input
                    placeholder="Search documents..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="pl-9 w-64"
                  />
                </div>
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="rounded-md border border-secondary-300 px-3 py-2 text-sm"
                >
                  <option value="all">All Status</option>
                  <option value="processed">Processed</option>
                  <option value="pending">Pending</option>
                </select>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            {isLoading && (
              <div className="space-y-4">
                {[1, 2, 3, 4, 5].map((i) => (
                  <div key={i} className="rounded-lg border border-secondary-200 p-4">
                    <Skeleton className="h-5 w-64" />
                    <Skeleton className="mt-2 h-4 w-32" />
                  </div>
                ))}
              </div>
            )}

            {!isLoading && filteredDocuments.length === 0 && (
              <div className="flex flex-col items-center justify-center py-12 text-center">
                <div className="rounded-full bg-secondary-100 p-4">
                  <DocumentTextIcon className="h-8 w-8 text-secondary-400" />
                </div>
                <p className="mt-3 font-medium text-secondary-900">No Documents Found</p>
                <p className="mt-1 text-sm text-secondary-500">
                  {searchTerm || statusFilter !== "all"
                    ? "Try adjusting your search or filters."
                    : "No documents have been uploaded yet."}
                </p>
              </div>
            )}

            {!isLoading && filteredDocuments.length > 0 && (
              <div className="space-y-3">
                {filteredDocuments.map((doc) => (
                  <div
                    key={doc.id}
                    className="rounded-lg border border-secondary-200 p-4 hover:bg-secondary-50 transition-colors"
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
                      <div className="flex items-center gap-2">
                        <Badge variant={doc.is_processed ? "success" : "warning"}>
                          {doc.is_processed ? "Processed" : "Pending"}
                        </Badge>
                        <Button variant="ghost" size="sm" disabled>
                          <ArrowPathRoundedSquareIcon className="h-4 w-4" />
                        </Button>
                        <Button variant="ghost" size="sm" disabled>
                          <TrashIcon className="h-4 w-4 text-red-500" />
                        </Button>
                      </div>
                    </div>
                    <div className="mt-3 flex items-center justify-between text-sm text-secondary-500">
                      <span>Uploaded: {formatDate(doc.created_at)}</span>
                      <span>{doc.chunk_count} chunks</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </ProtectedRoute>
  );
}
