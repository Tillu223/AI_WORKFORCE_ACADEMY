"use client";

import { useEffect, useState } from "react";
import { ProtectedRoute } from "@/components/auth";
import { ROLES } from "@/lib/constants";
import { useAuthStore } from "@/stores";
import { adminService } from "@/services/adminService";
import {
  AdminWelcomeHeader,
  PlatformOverview,
  UserManagementSection,
  OrganizationSection,
  LearningManagementSection,
  MentorManagementSection,
  DocumentManagementSection,
  ReportsAnalyticsSection,
  RecentAdminActivity,
} from "@/components/admin";
import type {
  AdminDashboardStats,
  AdminUser,
  Tenant,
  TenantStats,
  AdminLearningPath,
  MentorOverview,
  AdminDocument,
  DocumentStats,
  AnalyticsOverview,
  AdminActivity,
} from "@/types/admin";

const defaultStats: AdminDashboardStats = {
  total_users: 0,
  active_trainees: 0,
  total_mentors: 0,
  total_learning_paths: 0,
  total_courses: 0,
  total_documents: 0,
  pending_assignments: 0,
  average_completion_rate: 0,
};

const defaultTenantStats: TenantStats = {
  tenant_id: 0,
  tenant_name: "",
  total_users: 0,
  active_users: 0,
  total_courses: 0,
  total_learning_paths: 0,
  total_documents: 0,
};

const defaultDocumentStats: DocumentStats = {
  total_documents: 0,
  processed_documents: 0,
  pending_documents: 0,
  failed_documents: 0,
  total_chunks: 0,
  total_embeddings: 0,
};

const defaultAnalytics: AnalyticsOverview = {
  learning_progress: {
    total_enrollments: 0,
    completed_paths: 0,
    in_progress_paths: 0,
    average_progress_percentage: 0,
    completion_rate: 0,
  },
  assessment_performance: {
    total_assessments_taken: 0,
    average_score: 0,
    pass_rate: 0,
    top_performing_courses: [],
  },
  user_engagement: {
    daily_active_users: 0,
    weekly_active_users: 0,
    monthly_active_users: 0,
    average_session_duration_minutes: 0,
    total_chat_sessions: 0,
  },
  mentor_activity: {
    active_mentors: 0,
    total_feedback_given: 0,
    assignments_reviewed: 0,
    average_response_time_hours: 0,
  },
};

export default function AdminDashboard() {
  const { user } = useAuthStore();
  const tenantId = user?.tenant_id;

  const [isLoading, setIsLoading] = useState(true);
  const [stats, setStats] = useState<AdminDashboardStats>(defaultStats);
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const [tenantStats, setTenantStats] = useState<TenantStats | null>(defaultTenantStats);
  const [learningPaths, setLearningPaths] = useState<AdminLearningPath[]>([]);
  const [mentors, setMentors] = useState<MentorOverview[]>([]);
  const [documents, setDocuments] = useState<AdminDocument[]>([]);
  const [documentStats, setDocumentStats] = useState<DocumentStats>(defaultDocumentStats);
  const [analytics, setAnalytics] = useState<AnalyticsOverview>(defaultAnalytics);
  const [activities, setActivities] = useState<AdminActivity[]>([]);
  const [userSearchTerm, setUserSearchTerm] = useState("");

  useEffect(() => {
    async function fetchDashboardData() {
      if (!tenantId) {
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      try {
        const [
          statsData,
          usersData,
          tenantsData,
          tenantStatsData,
          learningPathsData,
          mentorsData,
          documentsData,
          documentStatsData,
          analyticsData,
          activitiesData,
        ] = await Promise.all([
          adminService.getStats(tenantId),
          adminService.getUsers(tenantId),
          adminService.getTenants(),
          adminService.getTenantStats(tenantId),
          adminService.getLearningPaths(tenantId),
          adminService.getMentors(tenantId),
          adminService.getDocuments(tenantId),
          adminService.getDocumentStats(tenantId),
          adminService.getAnalytics(tenantId),
          adminService.getActivity(tenantId),
        ]);

        setStats(statsData);
        setUsers(usersData);
        setTenants(tenantsData);
        setTenantStats(tenantStatsData);
        setLearningPaths(learningPathsData);
        setMentors(mentorsData);
        setDocuments(documentsData);
        setDocumentStats(documentStatsData);
        setAnalytics(analyticsData);
        setActivities(activitiesData);
      } catch (error) {
        console.error("Failed to fetch admin dashboard data:", error);
      } finally {
        setIsLoading(false);
      }
    }

    fetchDashboardData();
  }, [tenantId]);

  return (
    <ProtectedRoute allowedRoles={[ROLES.ADMIN]}>
      <div className="space-y-6">
        <AdminWelcomeHeader isLoading={isLoading} />

        <PlatformOverview stats={stats} isLoading={isLoading} />

        <div className="grid gap-6 lg:grid-cols-2">
          <UserManagementSection
            users={users}
            isLoading={isLoading}
            searchTerm={userSearchTerm}
            onSearchChange={setUserSearchTerm}
          />
          <OrganizationSection
            tenants={tenants}
            tenantStats={tenantStats}
            isLoading={isLoading}
          />
        </div>

        <LearningManagementSection learningPaths={learningPaths} isLoading={isLoading} />

        <div className="grid gap-6 lg:grid-cols-2">
          <MentorManagementSection mentors={mentors} isLoading={isLoading} />
          <DocumentManagementSection
            documents={documents}
            stats={documentStats}
            isLoading={isLoading}
          />
        </div>

        <ReportsAnalyticsSection analytics={analytics} isLoading={isLoading} />

        <RecentAdminActivity activities={activities} isLoading={isLoading} />
      </div>
    </ProtectedRoute>
  );
}
