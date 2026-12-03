export interface LearningPath {
  id: number;
  tenant_id: number;
  title: string;
  description: string;
  difficulty_level: "beginner" | "intermediate" | "advanced";
  estimated_hours: number;
  is_published: boolean;
  created_at: string;
  updated_at: string;
}

export interface Lesson {
  id: number;
  module_id: number;
  title: string;
  content: string;
  content_type: "text" | "video" | "quiz" | "exercise";
  sequence_order: number;
  duration_minutes: number;
  created_at: string;
  updated_at: string;
}

export interface Module {
  id: number;
  course_id: number;
  title: string;
  description: string;
  sequence_order: number;
  lessons?: Lesson[];
  created_at: string;
  updated_at: string;
}

export interface Course {
  id: number;
  learning_path_id: number;
  title: string;
  description: string;
  sequence_order: number;
  estimated_hours: number;
  is_published: boolean;
  modules?: Module[];
  created_at: string;
  updated_at: string;
}

export interface LearningPathWithCourses extends LearningPath {
  courses: Course[];
}

export interface Assignment {
  id: number;
  tenant_id: number;
  course_id: number;
  title: string;
  description: string;
  instructions: string;
  max_score: number;
  due_date: string | null;
  is_published: boolean;
  created_at: string;
  updated_at: string;
}

export interface AssignmentSubmission {
  id: number;
  assignment_id: number;
  user_id: number;
  content: string;
  score: number | null;
  feedback: string | null;
  submitted_at: string;
  graded_at: string | null;
}

export interface AssessmentQuestion {
  id: number;
  assessment_id: number;
  question_text: string;
  question_type: "multiple_choice" | "true_false" | "short_answer" | "essay";
  options: string[] | null;
  points: number;
  order: number;
  created_at: string;
  updated_at: string;
}

export interface Assessment {
  id: number;
  course_id: number;
  title: string;
  description: string;
  time_limit_minutes: number;
  passing_score: number;
  total_points: number;
  max_attempts?: number;
  is_published: boolean;
  created_at: string;
  updated_at: string;
  questions?: AssessmentQuestion[];
}

export interface AssessmentAttempt {
  id: number;
  assessment_id: number;
  user_id: number;
  score: number;
  passed: boolean;
  attempts: number;
  started_at: string;
  completed_at: string | null;
}

export interface AssessmentResult {
  user_id: number;
  assessment_id: number;
  score: number;
  passed: boolean;
  total_points: number;
  completed_at: string;
  answers?: Record<number, string>;
}

export interface UserSubmission {
  id: number;
  user_id: number;
  assignment_id: number;
  submission_text: string;
  submission_file_url?: string;
  is_graded: boolean;
  score?: number;
  max_score: number;
  feedback?: string;
  submitted_at: string;
  graded_at?: string;
  created_at: string;
  updated_at: string;
}

export interface ChatSession {
  id: number;
  user_id: number;
  title: string;
  context: string | null;
  is_active: boolean;
  lesson_id: number | null;
  total_messages: number;
  created_at: string;
  updated_at: string;
}

export interface ChatMessage {
  id: number;
  session_id: number;
  role: "user" | "assistant";
  content: string;
  created_at: string;
}

export interface ChatSessionDetail extends ChatSession {
  messages: ChatMessage[];
}

export interface ChatCompletionRequest {
  message: string;
  use_rag?: boolean;
  temperature?: number;
}

export interface ChatCompletionResponse {
  session_id: number;
  assistant_message: string;
  tokens_used: number;
  source_documents?: string[];
}

export interface TraineeDashboardStats {
  total_enrolled_paths: number;
  completed_courses: number;
  average_quiz_score: number;
  upcoming_deadlines: number;
  total_chat_sessions: number;
  achievements_earned: number;
}

export interface EnrolledLearningPath extends LearningPath {
  progress_percentage: number;
  courses_completed: number;
  total_courses: number;
  enrolled_at: string;
  last_accessed_at: string | null;
}

export interface RecentActivity {
  id: number;
  type: "course_completed" | "quiz_passed" | "assignment_submitted" | "chat_started" | "lesson_completed";
  title: string;
  description: string;
  timestamp: string;
  metadata?: Record<string, unknown>;
}

export interface MentorInfo {
  id: number;
  full_name: string;
  email: string;
  department: string;
  avatar_url?: string;
  meeting_link?: string;
  available_hours?: string;
}

// Phase 7.9.1: Enrollment types
export type EnrollmentStatus = "enrolled" | "completed" | "dropped";

export interface CourseEnrollment {
  id: number;
  tenant_id: number;
  user_id: number;
  course_id: number;
  status: EnrollmentStatus;
  enrolled_at: string;
  completed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface CourseEnrollmentWithDetails extends CourseEnrollment {
  course_title: string;
  course_description: string;
  learning_path_id: number;
  learning_path_title: string;
}

export interface LearningPathEnrollment {
  id: number;
  tenant_id: number;
  user_id: number;
  learning_path_id: number;
  status: EnrollmentStatus;
  enrolled_at: string;
  completed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface LearningPathEnrollmentWithDetails extends LearningPathEnrollment {
  learning_path_title: string;
  learning_path_description: string;
  difficulty_level: string;
  estimated_hours: number;
  course_count: number;
  courses_completed: number;
  progress_percentage: number;
}

export interface MyEnrollments {
  learning_paths: LearningPathEnrollmentWithDetails[];
  courses: CourseEnrollmentWithDetails[];
}

export interface EnrollmentCheckResponse {
  enrolled: boolean;
}

// Phase 7.9.2: Assignment Submission History
export interface AssignmentSubmissionHistoryItem {
  id: number;
  user_assignment_id: number;
  tenant_id: number;
  file_name: string | null;
  file_type: string | null;
  file_size: number | null;
  s3_key: string | null;
  s3_url: string | null;
  submission_text: string | null;
  submitted_at: string;
  created_at: string;
}

export interface MyAssignmentSubmission {
  assignment_id: number;
  assignment_title: string;
  status: string;
  is_submitted: boolean;
  is_graded: boolean;
  score: number | null;
  max_score: number | null;
  feedback: string | null;
  submitted_at: string | null;
  graded_at: string | null;
  submission_count: number;
  submissions: AssignmentSubmissionHistoryItem[];
}

// Phase 7.9.3: Assessment Results History
export interface AssessmentAttemptHistory {
  id: number;
  tenant_id: number;
  user_id: number;
  assessment_id: number;
  score: number;
  max_score: number;
  percentage: number;
  is_passed: boolean;
  started_at: string | null;
  completed_at: string | null;
  time_taken: number | null;
  created_at: string;
  updated_at: string;
}

export interface MyAssessmentResult {
  assessment_id: number;
  assessment_title: string;
  passing_score: number;
  total_points: number;
  attempts: AssessmentAttemptHistory[];
  best_score: number | null;
  best_percentage: number | null;
  is_passed: boolean;
  total_attempts: number;
}

// Phase 7.9.4: Course Progress Tracking
export interface LessonProgress {
  id: number;
  tenant_id: number;
  user_id: number;
  lesson_id: number;
  course_id: number;
  is_completed: boolean;
  completed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface LessonProgressWithDetails extends LessonProgress {
  lesson_title: string;
  lesson_content_type: string;
  lesson_sequence_order: number;
  module_id: number;
  module_title: string;
}

export interface CourseProgress {
  course_id: number;
  course_title: string;
  total_lessons: number;
  completed_lessons: number;
  progress_percentage: number;
  lesson_progress: LessonProgressWithDetails[];
}

export interface OverallProgress {
  total_courses_enrolled: number;
  total_courses_completed: number;
  total_lessons_completed: number;
  courses_progress: CourseProgress[];
}
