import api from "@/lib/api";
import type {
  AdminDashboardStats,
  AdminUser,
  UserCreateRequest,
  UserUpdateRequest,
  Tenant,
  TenantStats,
  TenantCreateRequest,
  TenantUpdateRequest,
  AdminLearningPath,
  AdminCourse,
  MentorOverview,
  AdminDocument,
  DocumentStats,
  AnalyticsOverview,
  AdminActivity,
} from "@/types/admin";
import type { LearningPath, Course } from "@/types/learning";

export const adminService = {
  async getStats(tenantId: number): Promise<AdminDashboardStats> {
    try {
      const [users, learningPaths, documents] = await Promise.all([
        api.get<AdminUser[]>("/users", { params: { tenant_id: tenantId } }),
        api.get<LearningPath[]>("/learning-paths", { params: { tenant_id: tenantId } }),
        api.get<AdminDocument[]>("/documents", { params: { tenant_id: tenantId } }),
      ]);

      const userList = users.data || [];
      const pathList = learningPaths.data || [];
      const docList = documents.data || [];

      const trainees = userList.filter((u) =>
        u.roles?.some((r) => r.name === "trainee")
      );
      const mentors = userList.filter((u) =>
        u.roles?.some((r) => r.name === "mentor")
      );

      return {
        total_users: userList.length,
        active_trainees: trainees.filter((t) => t.is_active).length,
        total_mentors: mentors.length,
        total_learning_paths: pathList.length,
        total_courses: 0,
        pending_assignments: 0,
        average_completion_rate: 0,
        total_documents: docList.length,
      };
    } catch (error) {
      console.warn("adminService.getStats: Error fetching stats", error);
      return {
        total_users: 0,
        active_trainees: 0,
        total_mentors: 0,
        total_learning_paths: 0,
        total_courses: 0,
        pending_assignments: 0,
        average_completion_rate: 0,
        total_documents: 0,
      };
    }
  },

  async getUsers(tenantId: number, skip = 0, limit = 100): Promise<AdminUser[]> {
    const response = await api.get<AdminUser[]>("/users", {
      params: { tenant_id: tenantId, skip, limit },
    });
    return response.data;
  },

  async getUser(userId: number): Promise<AdminUser> {
    const response = await api.get<AdminUser>(`/users/${userId}`);
    return response.data;
  },

  async createUser(_tenantId: number, _data: UserCreateRequest): Promise<AdminUser> {
    console.warn("adminService.createUser: API endpoint not fully implemented");
    throw new Error("User creation API not implemented");
  },

  async updateUser(userId: number, data: UserUpdateRequest): Promise<AdminUser> {
    const response = await api.put<AdminUser>(`/users/${userId}`, data);
    return response.data;
  },

  async deactivateUser(userId: number): Promise<void> {
    await api.delete(`/users/${userId}`);
  },

  // =========================================================================
  // Organization & Tenant Management (Phase 10D)
  // =========================================================================

  async getTenants(skip = 0, limit = 100): Promise<Tenant[]> {
    const response = await api.get<Tenant[]>("/organizations/tenants", {
      params: { skip, limit },
    });
    return response.data;
  },

  async getTenant(_tenantId: number): Promise<Tenant | null> {
    console.warn("adminService.getTenant: Single tenant API not available, use getTenants");
    return null;
  },

  async getTenantStats(tenantId: number): Promise<TenantStats | null> {
    const response = await api.get<TenantStats>(
      `/organizations/tenants/${tenantId}/stats`
    );
    return response.data;
  },

  async createTenant(_data: TenantCreateRequest): Promise<Tenant> {
    console.warn("adminService.createTenant: API not implemented");
    throw new Error("Tenant creation API not implemented");
  },

  async updateTenant(_tenantId: number, _data: TenantUpdateRequest): Promise<Tenant> {
    console.warn("adminService.updateTenant: API not implemented");
    throw new Error("Tenant update API not implemented");
  },

  async getLearningPaths(tenantId: number): Promise<AdminLearningPath[]> {
    const response = await api.get<LearningPath[]>("/learning-paths", {
      params: { tenant_id: tenantId },
    });
    return response.data.map((path) => ({
      ...path,
      total_enrollments: 0,
      total_courses: 0,
    }));
  },

  async getLearningPath(pathId: number): Promise<AdminLearningPath | null> {
    try {
      const response = await api.get<LearningPath>(`/learning-paths/${pathId}`);
      return {
        ...response.data,
        total_enrollments: 0,
        total_courses: 0,
      };
    } catch {
      return null;
    }
  },

  async getCourses(tenantId: number): Promise<AdminCourse[]> {
    try {
      // Single API call to fetch all courses for tenant (N+1 fix)
      const [coursesResponse, pathsResponse] = await Promise.all([
        api.get<Course[]>("/courses", { params: { all_tenant_courses: true } }),
        api.get<LearningPath[]>("/learning-paths", { params: { tenant_id: tenantId } }),
      ]);

      const courses = coursesResponse.data || [];
      const paths = pathsResponse.data || [];

      // Create lookup map for learning path titles
      const pathTitleMap = new Map(paths.map((p) => [p.id, p.title]));

      return courses.map((course) => ({
        ...course,
        learning_path_title: pathTitleMap.get(course.learning_path_id) || "Unknown",
        total_lessons: 0,
        total_assessments: 0,
      }));
    } catch (error) {
      console.warn("adminService.getCourses: Error fetching courses", error);
      return [];
    }
  },

  // =========================================================================
  // Mentor Oversight (Phase 10D)
  // =========================================================================

  async getMentors(skip = 0, limit = 100): Promise<MentorOverview[]> {
    const response = await api.get<MentorOverview[]>("/admin/mentors/overview", {
      params: { skip, limit },
    });
    return response.data;
  },

  async getMentorDetails(_userId: number): Promise<MentorOverview | null> {
    console.warn("adminService.getMentorDetails: API not implemented");
    return null;
  },

  async getDocuments(tenantId: number, skip = 0, limit = 100): Promise<AdminDocument[]> {
    const response = await api.get<AdminDocument[]>("/documents", {
      params: { tenant_id: tenantId, skip, limit },
    });
    return response.data.map((doc) => ({
      ...doc,
      description: doc.description || null,
      chunk_count: 0,
      created_by_name: "Unknown",
    }));
  },

  async getDocumentStats(tenantId: number): Promise<DocumentStats> {
    try {
      const response = await api.get<AdminDocument[]>("/documents", {
        params: { tenant_id: tenantId },
      });
      const docs = response.data || [];
      const processed = docs.filter((d) => d.is_processed);

      return {
        total_documents: docs.length,
        processed_documents: processed.length,
        pending_documents: docs.length - processed.length,
        total_chunks: 0,
        total_embeddings: 0,
      };
    } catch {
      return {
        total_documents: 0,
        processed_documents: 0,
        pending_documents: 0,
        total_chunks: 0,
        total_embeddings: 0,
      };
    }
  },

  async deleteDocument(documentId: number, tenantId: number): Promise<void> {
    await api.delete(`/documents/${documentId}`, {
      params: { tenant_id: tenantId },
    });
  },

  async processDocument(documentId: number, tenantId: number): Promise<void> {
    await api.post(`/documents/${documentId}/process`, null, {
      params: { tenant_id: tenantId },
    });
  },

  async getAnalytics(_tenantId: number): Promise<AnalyticsOverview> {
    console.warn("adminService.getAnalytics: Analytics API not implemented");
    return {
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
        average_response_time_hours: 0,
        assignments_reviewed: 0,
      },
    };
  },

  async getActivity(_tenantId: number): Promise<AdminActivity[]> {
    console.warn("adminService.getActivity: Activity log API not implemented");
    return [];
  },

  async getRoles(): Promise<{ id: number; name: string; description: string }[]> {
    console.warn("adminService.getRoles: Roles API not implemented");
    return [
      { id: 1, name: "trainee", description: "Trainee user" },
      { id: 2, name: "mentor", description: "Mentor user" },
      { id: 3, name: "instructor", description: "Instructor user" },
      { id: 4, name: "admin", description: "Administrator" },
    ];
  },
};
