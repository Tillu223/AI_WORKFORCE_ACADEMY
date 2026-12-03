import api from "@/lib/api";
import type {
  TraineeInfo,
  TraineeProgressDetail,
  PendingAssignmentReview,
  MentorFeedback,
  MentorFeedbackCreate,
  SupportRequest,
  MentorDashboardStats,
  MentorActivity,
  AssignmentSubmissionDetail,
  GradeSubmissionRequest,
} from "@/types/mentor";
import type { Assignment } from "@/types/learning";

export const mentorService = {
  async getTrainees(_tenantId: number): Promise<TraineeInfo[]> {
    // API NOT IMPLEMENTED: GET /api/v1/mentors/me/trainees
    // Returns empty array until backend implements mentor-trainee relationship
    console.warn("mentorService.getTrainees: API not implemented");
    return [];
  },

  async getTraineeProgress(
    _traineeId: number,
    _tenantId: number
  ): Promise<TraineeProgressDetail | null> {
    // API NOT IMPLEMENTED: GET /api/v1/mentors/trainees/{traineeId}/progress
    console.warn("mentorService.getTraineeProgress: API not implemented");
    return null;
  },

  async getPendingAssignmentReviews(
    _tenantId: number
  ): Promise<PendingAssignmentReview[]> {
    // API NOT IMPLEMENTED: GET /api/v1/mentors/me/assignments/pending-review
    // Workaround: Cannot filter by mentor's trainees without relationship table
    console.warn(
      "mentorService.getPendingAssignmentReviews: API not implemented"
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

  async getFeedback(
    _tenantId: number,
    _traineeId?: number
  ): Promise<MentorFeedback[]> {
    // API NOT IMPLEMENTED: GET /api/v1/mentors/me/feedback
    console.warn("mentorService.getFeedback: API not implemented");
    return [];
  },

  async addFeedback(
    _tenantId: number,
    _feedback: MentorFeedbackCreate
  ): Promise<MentorFeedback> {
    // API NOT IMPLEMENTED: POST /api/v1/mentors/feedback
    console.warn("mentorService.addFeedback: API not implemented");
    throw new Error("Feedback API not implemented");
  },

  async getSupportRequests(_tenantId: number): Promise<SupportRequest[]> {
    // API NOT IMPLEMENTED: GET /api/v1/mentors/me/support-requests
    console.warn("mentorService.getSupportRequests: API not implemented");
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
