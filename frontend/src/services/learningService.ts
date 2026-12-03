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
} from "@/types/learning";

export const learningService = {
  async getLearningPaths(tenantId: number): Promise<LearningPath[]> {
    const response = await api.get<LearningPath[]>("/learning-paths", {
      params: { tenant_id: tenantId },
    });
    return response.data;
  },

  async enrollInPath(pathId: number, userId: number): Promise<void> {
    await api.post(`/learning-paths/${pathId}/enroll`, null, {
      params: { user_id: userId },
    });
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
