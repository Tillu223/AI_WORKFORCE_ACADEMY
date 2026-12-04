import api from "@/lib/api";
import type {
  LearningPath,
  LearningPathWithCourses,
  Course,
  Assignment,
  Assessment,
  AssessmentQuestion,
  AssessmentResult,
  UserSubmission,
  ChatSession,
  ChatSessionDetail,
  ChatCompletionRequest,
  ChatCompletionResponse,
  CourseEnrollment,
  CourseEnrollmentWithDetails,
  LearningPathEnrollment,
  LearningPathEnrollmentWithDetails,
  MyEnrollments,
  EnrollmentCheckResponse,
  // Phase 7.9.2: Assignment Submission History
  MyAssignmentSubmission,
  // Phase 7.9.3: Assessment Results History
  MyAssessmentResult,
  // Phase 7.9.4: Course Progress Tracking
  LessonProgress,
  CourseProgress,
  OverallProgress,
} from "@/types/learning";

export const learningService = {
  async getLearningPaths(tenantId: number): Promise<LearningPath[]> {
    const response = await api.get<LearningPath[]>("/learning-paths", {
      params: { tenant_id: tenantId },
    });
    return response.data;
  },

  /**
   * @deprecated Use enrollmentService.enrollInLearningPath() instead.
   * This method is kept for backwards compatibility but should not be used.
   */
  async enrollInPath(pathId: number, _userId: number): Promise<void> {
    // Security: User ID is now derived from JWT token, not client-supplied
    await api.post(`/enrollments/learning-paths/${pathId}`);
  },

  async getLearningPath(pathId: number): Promise<LearningPathWithCourses> {
    const response = await api.get<LearningPathWithCourses>(
      `/learning-paths/${pathId}`
    );
    return response.data;
  },

  async getCourses(learningPathId: number): Promise<Course[]> {
    const response = await api.get<Course[]>("/courses", {
      params: { learning_path_id: learningPathId },
    });
    return response.data;
  },

  async getAllTenantCourses(): Promise<Course[]> {
    const response = await api.get<Course[]>("/courses", {
      params: { all_tenant_courses: true },
    });
    return response.data;
  },

  async getCourse(courseId: number): Promise<Course> {
    const response = await api.get<Course>(`/courses/${courseId}`);
    return response.data;
  },

  async getAssignments(tenantId: number): Promise<Assignment[]> {
    const response = await api.get<Assignment[]>("/assignments", {
      params: { tenant_id: tenantId },
    });
    return response.data;
  },

  async getAssignment(id: number): Promise<Assignment> {
    const response = await api.get<Assignment>(`/assignments/${id}`);
    return response.data;
  },

  async submitAssignment(
    assignmentId: number,
    data: { user_id: number; submission_text: string }
  ): Promise<UserSubmission> {
    const response = await api.post<UserSubmission>(
      `/assignments/${assignmentId}/submit`,
      { submission_text: data.submission_text },
      { params: { user_id: data.user_id } }
    );
    return response.data;
  },

  async getAssessments(courseId: number): Promise<Assessment[]> {
    const response = await api.get<Assessment[]>("/assessments", {
      params: { course_id: courseId },
    });
    return response.data;
  },

  async getAssessment(assessmentId: number): Promise<Assessment> {
    const response = await api.get<Assessment>(`/assessments/${assessmentId}`);
    return response.data;
  },

  async startAssessment(id: number): Promise<{ attempt_id: number }> {
    // Note: user_id is now derived from JWT token on the backend
    const response = await api.post(`/assessments/${id}/start`);
    return response.data;
  },

  async getAssessmentQuestions(
    assessmentId: number
  ): Promise<AssessmentQuestion[]> {
    const response = await api.get<AssessmentQuestion[]>(
      `/assessments/${assessmentId}/questions`
    );
    return response.data;
  },

  async submitAssessment(
    assessmentId: number,
    data: { answers: Record<number, string> }
  ): Promise<AssessmentResult> {
    // Note: user_id is now derived from JWT token on the backend
    const response = await api.post<AssessmentResult>(
      `/assessments/${assessmentId}/submit`,
      { answers: data.answers }
    );
    return response.data;
  },

  async getAssessmentResults(
    id: number
  ): Promise<{ score: number; passed: boolean; feedback?: string }> {
    // Note: user_id is now derived from JWT token on the backend
    const response = await api.get(`/assessments/${id}/results`);
    return response.data;
  },
};

export const chatService = {
  async createSession(
    tenantId: number,
    userId: number,
    title: string,
    context?: string
  ): Promise<ChatSession> {
    const response = await api.post<ChatSession>(
      "/chat/sessions",
      { title, context },
      { params: { tenant_id: tenantId, user_id: userId } }
    );
    return response.data;
  },

  async getSessions(
    userId: number,
    tenantId: number,
    skip = 0,
    limit = 100
  ): Promise<ChatSession[]> {
    const response = await api.get<ChatSession[]>("/chat/sessions", {
      params: { user_id: userId, tenant_id: tenantId, skip, limit },
    });
    return response.data;
  },

  async getSession(sessionId: number): Promise<ChatSessionDetail> {
    const response = await api.get<ChatSessionDetail>(
      `/chat/sessions/${sessionId}`
    );
    return response.data;
  },

  async sendMessage(
    sessionId: number,
    tenantId: number,
    request: ChatCompletionRequest
  ): Promise<ChatCompletionResponse> {
    const response = await api.post<ChatCompletionResponse>(
      `/chat/sessions/${sessionId}/messages`,
      request,
      { params: { tenant_id: tenantId } }
    );
    return response.data;
  },

  async closeSession(sessionId: number, tenantId: number): Promise<void> {
    await api.delete(`/chat/sessions/${sessionId}`, {
      params: { tenant_id: tenantId },
    });
  },
};

/**
 * Enrollment service for secure enrollment operations.
 * Phase 7.9.1: User identity is derived from JWT token, never client-supplied.
 */
export const enrollmentService = {
  // =========================================================================
  // Learning Path Enrollments
  // =========================================================================

  async getMyEnrollments(): Promise<MyEnrollments> {
    const response = await api.get<MyEnrollments>("/enrollments/me");
    return response.data;
  },

  async getMyLearningPathEnrollments(): Promise<LearningPathEnrollmentWithDetails[]> {
    const response = await api.get<LearningPathEnrollmentWithDetails[]>(
      "/enrollments/learning-paths"
    );
    return response.data;
  },

  async enrollInLearningPath(learningPathId: number): Promise<LearningPathEnrollment> {
    const response = await api.post<LearningPathEnrollment>(
      `/enrollments/learning-paths/${learningPathId}`
    );
    return response.data;
  },

  async unenrollFromLearningPath(learningPathId: number): Promise<void> {
    await api.delete(`/enrollments/learning-paths/${learningPathId}`);
  },

  async getLearningPathEnrollment(
    learningPathId: number
  ): Promise<LearningPathEnrollment> {
    const response = await api.get<LearningPathEnrollment>(
      `/enrollments/learning-paths/${learningPathId}`
    );
    return response.data;
  },

  async checkLearningPathEnrollment(
    learningPathId: number
  ): Promise<EnrollmentCheckResponse> {
    const response = await api.get<EnrollmentCheckResponse>(
      `/enrollments/learning-paths/${learningPathId}/check`
    );
    return response.data;
  },

  // =========================================================================
  // Course Enrollments
  // =========================================================================

  async getMyCourseEnrollments(): Promise<CourseEnrollmentWithDetails[]> {
    const response = await api.get<CourseEnrollmentWithDetails[]>(
      "/enrollments/courses"
    );
    return response.data;
  },

  async enrollInCourse(courseId: number): Promise<CourseEnrollment> {
    const response = await api.post<CourseEnrollment>(
      `/enrollments/courses/${courseId}`
    );
    return response.data;
  },

  async unenrollFromCourse(courseId: number): Promise<void> {
    await api.delete(`/enrollments/courses/${courseId}`);
  },

  async getCourseEnrollment(courseId: number): Promise<CourseEnrollment> {
    const response = await api.get<CourseEnrollment>(
      `/enrollments/courses/${courseId}`
    );
    return response.data;
  },

  async checkCourseEnrollment(courseId: number): Promise<EnrollmentCheckResponse> {
    const response = await api.get<EnrollmentCheckResponse>(
      `/enrollments/courses/${courseId}/check`
    );
    return response.data;
  },
};

/**
 * Progress service for tracking learning progress.
 * Phases 7.9.2, 7.9.3, 7.9.4: User identity is derived from JWT token.
 */
export const progressService = {
  // =========================================================================
  // Phase 7.9.4: Lesson Progress Tracking
  // =========================================================================

  async markLessonComplete(lessonId: number): Promise<LessonProgress> {
    const response = await api.post<LessonProgress>(
      `/progress/lessons/${lessonId}/complete`
    );
    return response.data;
  },

  async markLessonIncomplete(lessonId: number): Promise<LessonProgress> {
    const response = await api.post<LessonProgress>(
      `/progress/lessons/${lessonId}/incomplete`
    );
    return response.data;
  },

  async getLessonProgress(lessonId: number): Promise<LessonProgress | null> {
    try {
      const response = await api.get<LessonProgress>(
        `/progress/lessons/${lessonId}`
      );
      return response.data;
    } catch {
      return null;
    }
  },

  async getCourseProgress(courseId: number): Promise<CourseProgress> {
    const response = await api.get<CourseProgress>(
      `/progress/courses/${courseId}`
    );
    return response.data;
  },

  async getOverallProgress(): Promise<OverallProgress> {
    const response = await api.get<OverallProgress>("/progress/me");
    return response.data;
  },

  // =========================================================================
  // Phase 7.9.2: Assignment Submission History
  // =========================================================================

  async getMySubmissions(
    skip = 0,
    limit = 100
  ): Promise<MyAssignmentSubmission[]> {
    const response = await api.get<MyAssignmentSubmission[]>(
      "/assignments/me/submissions",
      { params: { skip, limit } }
    );
    return response.data;
  },

  async getMyAssignmentSubmission(
    assignmentId: number
  ): Promise<MyAssignmentSubmission> {
    const response = await api.get<MyAssignmentSubmission>(
      `/assignments/${assignmentId}/me`
    );
    return response.data;
  },

  // =========================================================================
  // Phase 7.9.3: Assessment Results History
  // =========================================================================

  async getMyAssessmentResults(
    skip = 0,
    limit = 100
  ): Promise<MyAssessmentResult[]> {
    const response = await api.get<MyAssessmentResult[]>(
      "/assessments/me/results",
      { params: { skip, limit } }
    );
    return response.data;
  },

  async getMyAssessmentHistory(assessmentId: number): Promise<MyAssessmentResult> {
    const response = await api.get<MyAssessmentResult>(
      `/assessments/${assessmentId}/me/history`
    );
    return response.data;
  },
};
