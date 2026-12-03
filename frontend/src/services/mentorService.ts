import api from "@/lib/api";
import type {
  TraineeInfo,
  TraineeProgressDetail,
  TraineeSummary,
  PendingAssignmentReview,
  MentorFeedback,
  MentorFeedbackCreate,
  MentorFeedbackUpdate,
  MentorFeedbackResponse,
  SupportRequest,
  SupportRequestMentorResponse,
  SupportRequestStatus,
  MentorDashboardStats,
  MentorActivity,
  AssignmentSubmissionDetail,
  GradeSubmissionRequest,
} from "@/types/mentor";
import type { Assignment } from "@/types/learning";

/**
 * Mentor service for Phase 10D mentor-trainee functionality.
 * All endpoints derive user/tenant identity from JWT token.
 */
export const mentorService = {
  // =========================================================================
  // Trainee Management (Phase 10D)
  // =========================================================================

  async getMyTrainees(skip = 0, limit = 100): Promise<TraineeSummary[]> {
    const response = await api.get<TraineeSummary[]>("/mentors/me/trainees", {
      params: { skip, limit },
    });
    return response.data;
  },

  async getTraineeProgress(traineeId: number): Promise<TraineeProgressDetail> {
    const response = await api.get<TraineeProgressDetail>(
      `/mentors/me/trainees/${traineeId}/progress`
    );
    return response.data;
  },

  /** @deprecated Use getMyTrainees instead */
  async getTrainees(_tenantId: number): Promise<TraineeInfo[]> {
    console.warn("mentorService.getTrainees is deprecated. Use getMyTrainees instead.");
    return [];
  },

  async getPendingAssignmentReviews(
    _tenantId: number
  ): Promise<PendingAssignmentReview[]> {
    console.warn(
      "mentorService.getPendingAssignmentReviews: Use assignment endpoints instead"
    );
    return [];
  },

  async getAssignmentSubmissions(
    assignmentId: number,
    tenantId: number
  ): Promise<AssignmentSubmissionDetail[]> {
    const response = await api.get<AssignmentSubmissionDetail[]>(
      `/assignments/${assignmentId}/submissions`,
      {
        params: { tenant_id: tenantId },
      }
    );
    return response.data;
  },

  async gradeSubmission(
    assignmentId: number,
    userId: number,
    gradeData: GradeSubmissionRequest
  ): Promise<AssignmentSubmissionDetail> {
    // Note: This requires instructor or admin role, not mentor role
    const response = await api.post<AssignmentSubmissionDetail>(
      `/assignments/${assignmentId}/grade/${userId}`,
      gradeData
    );
    return response.data;
  },

  // =========================================================================
  // Mentor Feedback (Phase 10D)
  // =========================================================================

  async getMyFeedback(
    traineeId?: number,
    skip = 0,
    limit = 100
  ): Promise<MentorFeedbackResponse[]> {
    const params: Record<string, unknown> = { skip, limit };
    if (traineeId !== undefined) {
      params.trainee_id = traineeId;
    }
    const response = await api.get<MentorFeedbackResponse[]>(
      "/mentors/me/feedback",
      { params }
    );
    return response.data;
  },

  async createFeedback(
    feedback: MentorFeedbackCreate
  ): Promise<MentorFeedbackResponse> {
    const response = await api.post<MentorFeedbackResponse>(
      "/mentors/me/feedback",
      feedback
    );
    return response.data;
  },

  async updateFeedback(
    feedbackId: number,
    update: MentorFeedbackUpdate
  ): Promise<MentorFeedbackResponse> {
    const response = await api.put<MentorFeedbackResponse>(
      `/mentors/me/feedback/${feedbackId}`,
      update
    );
    return response.data;
  },

  /** @deprecated Use getMyFeedback instead */
  async getFeedback(
    _tenantId: number,
    _traineeId?: number
  ): Promise<MentorFeedback[]> {
    console.warn("mentorService.getFeedback is deprecated. Use getMyFeedback instead.");
    return [];
  },

  /** @deprecated Use createFeedback instead */
  async addFeedback(
    _tenantId: number,
    _feedback: MentorFeedbackCreate
  ): Promise<MentorFeedback> {
    console.warn("mentorService.addFeedback is deprecated. Use createFeedback instead.");
    throw new Error("Use createFeedback instead");
  },

  // =========================================================================
  // Support Requests (Phase 10D)
  // =========================================================================

  async getMySupportRequests(
    skip = 0,
    limit = 100
  ): Promise<SupportRequestMentorResponse[]> {
    const response = await api.get<SupportRequestMentorResponse[]>(
      "/mentors/me/support-requests",
      { params: { skip, limit } }
    );
    return response.data;
  },

  async updateSupportRequestStatus(
    requestId: number,
    status: SupportRequestStatus
  ): Promise<SupportRequestMentorResponse> {
    const response = await api.put<SupportRequestMentorResponse>(
      `/mentors/me/support-requests/${requestId}/status`,
      { status }
    );
    return response.data;
  },

  /** @deprecated Use getMySupportRequests instead */
  async getSupportRequests(_tenantId: number): Promise<SupportRequest[]> {
    console.warn("mentorService.getSupportRequests is deprecated. Use getMySupportRequests instead.");
    return [];
  },

  async getStats(_tenantId: number): Promise<MentorDashboardStats> {
    // API NOT IMPLEMENTED: GET /api/v1/mentors/me/stats
    // Return placeholder stats
    console.warn("mentorService.getStats: API not implemented");
    return {
      total_trainees: 0,
      active_trainees: 0,
      pending_evaluations: 0,
      assignments_to_review: 0,
      feedback_given_this_month: 0,
      average_trainee_progress: 0,
      escalations_pending: 0,
    };
  },

  async getActivity(_tenantId: number): Promise<MentorActivity[]> {
    // API NOT IMPLEMENTED: GET /api/v1/mentors/me/activity
    console.warn("mentorService.getActivity: API not implemented");
    return [];
  },

  async getAssignments(tenantId: number): Promise<Assignment[]> {
    const response = await api.get<Assignment[]>("/assignments", {
      params: { tenant_id: tenantId },
    });
    return response.data;
  },
};
