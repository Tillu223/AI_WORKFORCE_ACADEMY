export interface TraineeInfo {
  id: number;
  user_id: number;
  full_name: string;
  email: string;
  department: string | null;
  avatar_url: string | null;
  assigned_at: string;
  is_active: boolean;
  progress_summary: TraineeProgressSummary;
}

export interface TraineeProgressSummary {
  enrolled_paths: number;
  completed_courses: number;
  pending_assignments: number;
  average_score: number;
}

export interface TraineeProgressDetail {
  trainee_id: number;
  full_name: string;
  enrolled_paths: TraineeEnrolledPath[];
  recent_assessments: TraineeAssessmentResult[];
  pending_assignments: number;
  total_learning_hours: number;
  last_active_at: string | null;
}

export interface TraineeEnrolledPath {
  id: number;
  title: string;
  progress_percentage: number;
  courses_completed: number;
  total_courses: number;
  last_accessed_at: string | null;
}

export interface TraineeAssessmentResult {
  id: number;
  title: string;
  score: number;
  passed: boolean;
  completed_at: string;
}

export interface PendingAssignmentReview {
  id: number;
  assignment_id: number;
  assignment_title: string;
  trainee_id: number;
  trainee_name: string;
  submitted_at: string;
  due_date: string | null;
  max_score: number;
  submission_text: string | null;
  submission_file_url: string | null;
  is_late: boolean;
}

export type FeedbackType = "general" | "progress" | "assignment" | "assessment";

export interface MentorFeedback {
  id: number;
  mentor_id: number;
  trainee_id: number;
  tenant_id: number;
  feedback_type: FeedbackType;
  subject: string;
  content: string;
  is_private: boolean;
  created_at: string;
  updated_at: string;
}

export interface MentorFeedbackResponse extends MentorFeedback {
  trainee_name: string | null;
}

export interface MentorFeedbackCreate {
  trainee_id: number;
  feedback_type: FeedbackType;
  subject: string;
  content: string;
  is_private?: boolean;
}

export interface MentorFeedbackUpdate {
  subject?: string;
  content?: string;
  is_private?: boolean;
}

export type SupportRequestPriority = "low" | "medium" | "high" | "urgent";
export type SupportRequestStatus = "open" | "in_progress" | "resolved" | "closed";

export interface SupportRequest {
  id: number;
  trainee_id: number;
  mentor_id: number | null;
  tenant_id: number;
  subject: string;
  content: string;
  priority: SupportRequestPriority;
  status: SupportRequestStatus;
  created_at: string;
  updated_at: string;
  resolved_at: string | null;
}

export interface SupportRequestCreate {
  subject: string;
  content: string;
  priority?: SupportRequestPriority;
}

export interface SupportRequestMentorResponse extends SupportRequest {
  trainee_name: string | null;
}

export interface SupportRequestTraineeResponse extends SupportRequest {
  mentor_name: string | null;
}

export interface MentorDashboardStats {
  total_trainees: number;
  active_trainees: number;
  pending_evaluations: number;
  assignments_to_review: number;
  feedback_given_this_month: number;
  average_trainee_progress: number;
  escalations_pending: number;
}

export interface MentorActivity {
  id: number;
  type: "assignment_graded" | "feedback_given" | "trainee_assigned" | "support_resolved";
  title: string;
  description: string;
  timestamp: string;
  metadata?: Record<string, unknown>;
}

export interface AssignmentSubmissionDetail {
  id: number;
  user_id: number;
  assignment_id: number;
  tenant_id: number;
  status: string;
  is_submitted: boolean;
  is_graded: boolean;
  score: number | null;
  feedback: string | null;
  submitted_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface GradeSubmissionRequest {
  score: number;
  feedback?: string;
}

// Phase 10D: Admin types for mentor oversight
export interface MentorOverview {
  id: number;
  full_name: string;
  email: string;
  avatar_url: string | null;
  active_trainees: number;
  feedback_this_month: number;
  open_support_requests: number;
  last_active_at: string | null;
}

export interface TenantInfo {
  id: number;
  organization_id: number;
  name: string;
  slug: string;
  description: string | null;
  is_active: boolean;
  max_users: number;
  created_at: string;
}

export interface TenantStats {
  tenant_id: number;
  tenant_name: string;
  total_users: number;
  active_users: number;
  total_mentors: number;
  total_trainees: number;
  total_courses: number;
  total_assignments: number;
}

// Phase 10D: Trainee summary for mentor dashboard
export interface TraineeSummary {
  id: number;
  full_name: string;
  email: string;
  avatar_url: string | null;
  assigned_at: string;
  courses_enrolled: number;
  courses_completed: number;
  assignments_pending: number;
  last_active_at: string | null;
}
