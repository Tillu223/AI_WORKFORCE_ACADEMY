export interface AdminDashboardStats {
  total_users: number;
  active_trainees: number;
  total_mentors: number;
  total_learning_paths: number;
  total_courses: number;
  pending_assignments: number;
  average_completion_rate: number;
  total_documents: number;
}

export interface AdminUser {
  id: number;
  email: string;
  username: string;
  full_name: string;
  department: string | null;
  is_active: boolean;
  is_verified: boolean;
  tenant_id: number;
  roles: AdminRole[];
  created_at: string;
  updated_at: string;
  last_login: string | null;
}

export interface AdminRole {
  id: number;
  name: string;
  description: string | null;
}

export interface UserCreateRequest {
  email: string;
  username: string;
  password: string;
  full_name: string;
  department?: string;
  tenant_id: number;
  role_ids?: number[];
}

export interface UserUpdateRequest {
  email?: string;
  username?: string;
  full_name?: string;
  department?: string;
  is_active?: boolean;
  role_ids?: number[];
}

export interface Tenant {
  id: number;
  name: string;
  subdomain: string;
  description?: string;
  is_active: boolean;
  settings: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
}

export interface TenantStats {
  tenant_id: number;
  tenant_name: string;
  total_users: number;
  active_users: number;
  total_courses: number;
  total_learning_paths: number;
  total_documents?: number;
}

export interface TenantCreateRequest {
  name: string;
  subdomain: string;
  settings?: Record<string, unknown>;
}

export interface TenantUpdateRequest {
  name?: string;
  subdomain?: string;
  is_active?: boolean;
  settings?: Record<string, unknown>;
}

export interface AdminLearningPath {
  id: number;
  tenant_id: number;
  title: string;
  description: string;
  difficulty_level: "beginner" | "intermediate" | "advanced";
  estimated_hours: number;
  is_published: boolean;
  total_enrollments: number;
  total_courses: number;
  course_count?: number;
  enrollment_count?: number;
  created_at: string;
  updated_at: string;
}

export interface AdminCourse {
  id: number;
  learning_path_id: number;
  learning_path_title: string;
  title: string;
  description: string;
  sequence_order: number;
  estimated_hours: number;
  is_published: boolean;
  total_lessons: number;
  total_assessments: number;
  module_count?: number;
  enrollment_count?: number;
  instructor_name?: string;
  created_at: string;
  updated_at: string;
}

export interface MentorOverview {
  id: number;
  user_id: number;
  full_name: string;
  email: string;
  department: string | null;
  assigned_trainees: number;
  active_trainees: number;
  pending_reviews: number;
  feedback_given_this_month: number;
  last_active_at: string | null;
}

export interface AdminDocument {
  id: number;
  tenant_id: number;
  title: string;
  description: string | null;
  file_name: string;
  file_type: string;
  file_size: number;
  s3_url: string | null;
  is_processed: boolean;
  chunk_count: number;
  created_by: number;
  created_by_name: string;
  created_at: string;
  updated_at: string;
}

export interface DocumentStats {
  total_documents: number;
  processed_documents: number;
  pending_documents: number;
  failed_documents?: number;
  total_chunks: number;
  total_embeddings: number;
}

export interface AnalyticsOverview {
  learning_progress: LearningProgressMetrics;
  assessment_performance: AssessmentPerformanceMetrics;
  user_engagement: UserEngagementMetrics;
  mentor_activity: MentorActivityMetrics;
}

export interface LearningProgressMetrics {
  total_enrollments: number;
  completed_paths: number;
  in_progress_paths: number;
  average_progress_percentage: number;
  completion_rate: number;
}

export interface AssessmentPerformanceMetrics {
  total_assessments_taken: number;
  average_score: number;
  pass_rate: number;
  top_performing_courses: TopPerformingCourse[];
}

export interface TopPerformingCourse {
  course_id: number;
  course_title: string;
  average_score: number;
  total_attempts: number;
}

export interface UserEngagementMetrics {
  daily_active_users: number;
  weekly_active_users: number;
  monthly_active_users: number;
  average_session_duration_minutes: number;
  total_chat_sessions: number;
}

export interface MentorActivityMetrics {
  active_mentors: number;
  total_feedback_given: number;
  average_response_time_hours: number;
  assignments_reviewed: number;
}

export interface AdminActivity {
  id: number;
  type: AdminActivityType;
  description: string;
  performed_by: string;
  target_type: string;
  target_id: number;
  timestamp: string;
  metadata?: Record<string, unknown>;
}

export type AdminActivityType =
  | "user_created"
  | "user_updated"
  | "user_deactivated"
  | "tenant_created"
  | "tenant_updated"
  | "course_created"
  | "course_updated"
  | "learning_path_created"
  | "learning_path_updated"
  | "document_uploaded"
  | "document_processed"
  | "settings_updated";
