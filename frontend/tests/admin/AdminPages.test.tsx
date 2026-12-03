import React from "react";
import { render, screen, waitFor } from "@testing-library/react";
import "@testing-library/jest-dom";
import { ROLES } from "@/lib/constants";

// Mock useAuthStore
const mockUser = {
  id: 1,
  email: "admin@test.com",
  first_name: "Admin",
  last_name: "User",
  full_name: "Admin User",
  role: "admin",
  tenant_id: 1,
  is_active: true,
};

jest.mock("@/stores", () => ({
  useAuthStore: () => ({
    user: mockUser,
    isAuthenticated: true,
    hasRole: (role: string) => role.toLowerCase() === "admin",
    getPrimaryRole: () => ROLES.ADMIN,
    isLoading: false,
  }),
}));

// Mock next/navigation
const mockReplace = jest.fn();
jest.mock("next/navigation", () => ({
  useRouter: () => ({
    replace: mockReplace,
    push: jest.fn(),
  }),
  usePathname: () => "/admin",
}));

// Mock next/link
jest.mock("next/link", () => {
  return ({ children, href }: { children: React.ReactNode; href: string }) => (
    <a href={href}>{children}</a>
  );
});

// Mock adminService
jest.mock("@/services/adminService", () => ({
  adminService: {
    getStats: jest.fn().mockResolvedValue({
      total_users: 100,
      active_trainees: 80,
      total_mentors: 10,
      total_learning_paths: 5,
      total_courses: 25,
      pending_assignments: 15,
      average_completion_rate: 65,
      total_documents: 50,
    }),
    getUsers: jest.fn().mockResolvedValue([
      {
        id: 1,
        email: "user1@test.com",
        username: "user1",
        full_name: "John Doe",
        department: "Engineering",
        is_active: true,
        is_verified: true,
        tenant_id: 1,
        roles: [{ id: 2, name: "mentor", description: "Mentor" }],
        created_at: "2024-01-15T00:00:00Z",
        updated_at: "2024-01-15T00:00:00Z",
        last_login: "2024-03-01T10:00:00Z",
      },
    ]),
    getRoles: jest.fn().mockResolvedValue([
      { id: 1, name: "admin", description: "Administrator" },
      { id: 2, name: "mentor", description: "Mentor" },
      { id: 3, name: "trainee", description: "Trainee" },
    ]),
    getTenants: jest.fn().mockResolvedValue([
      {
        id: 1,
        name: "Acme Corp",
        subdomain: "acme",
        is_active: true,
        settings: null,
        created_at: "2024-01-01T00:00:00Z",
        updated_at: "2024-01-01T00:00:00Z",
      },
    ]),
    getTenantStats: jest.fn().mockResolvedValue({
      tenant_id: 1,
      tenant_name: "Acme Corp",
      total_users: 50,
      active_users: 45,
      total_courses: 20,
      total_learning_paths: 5,
    }),
    getLearningPaths: jest.fn().mockResolvedValue([
      {
        id: 1,
        tenant_id: 1,
        title: "Full Stack Development",
        description: "Learn full stack development",
        difficulty_level: "intermediate",
        estimated_hours: 120,
        is_published: true,
        total_enrollments: 85,
        total_courses: 12,
        created_at: "2024-01-01T00:00:00Z",
        updated_at: "2024-01-01T00:00:00Z",
      },
    ]),
    getCourses: jest.fn().mockResolvedValue([
      {
        id: 1,
        learning_path_id: 1,
        learning_path_title: "Full Stack Development",
        title: "React Fundamentals",
        description: "Learn React basics",
        sequence_order: 1,
        estimated_hours: 20,
        is_published: true,
        total_lessons: 15,
        total_assessments: 3,
        created_at: "2024-01-01T00:00:00Z",
        updated_at: "2024-01-01T00:00:00Z",
      },
    ]),
    getMentors: jest.fn().mockResolvedValue([
      {
        id: 1,
        user_id: 101,
        full_name: "Sarah Johnson",
        email: "sarah@test.com",
        department: "Engineering",
        assigned_trainees: 8,
        active_trainees: 6,
        pending_reviews: 3,
        feedback_given_this_month: 15,
        last_active_at: "2024-03-01T10:00:00Z",
      },
    ]),
    getDocuments: jest.fn().mockResolvedValue([
      {
        id: 1,
        tenant_id: 1,
        title: "Company Handbook",
        description: "Employee handbook",
        file_name: "handbook.pdf",
        file_type: "application/pdf",
        file_size: 1024000,
        s3_url: null,
        is_processed: true,
        chunk_count: 45,
        created_by: 1,
        created_by_name: "Admin User",
        created_at: "2024-01-15T00:00:00Z",
        updated_at: "2024-01-15T00:00:00Z",
      },
    ]),
    getDocumentStats: jest.fn().mockResolvedValue({
      total_documents: 50,
      processed_documents: 45,
      pending_documents: 5,
      total_chunks: 1200,
      total_embeddings: 1200,
    }),
    getAnalytics: jest.fn().mockResolvedValue({
      learning_progress: {
        total_enrollments: 250,
        completed_paths: 85,
        in_progress_paths: 165,
        average_progress_percentage: 62.5,
        completion_rate: 34,
      },
      assessment_performance: {
        total_assessments_taken: 1500,
        average_score: 78.5,
        pass_rate: 85,
        top_performing_courses: [],
      },
      user_engagement: {
        daily_active_users: 45,
        weekly_active_users: 120,
        monthly_active_users: 180,
        average_session_duration_minutes: 35,
        total_chat_sessions: 450,
      },
      mentor_activity: {
        active_mentors: 12,
        total_feedback_given: 340,
        average_response_time_hours: 4.5,
        assignments_reviewed: 280,
      },
    }),
    getRecentActivity: jest.fn().mockResolvedValue([]),
  },
}));

// Import pages after mocks are set up
import AdminUsersPage from "@/app/(dashboard)/admin/users/page";
import AdminOrganizationsPage from "@/app/(dashboard)/admin/organizations/page";
import AdminLearningPathsPage from "@/app/(dashboard)/admin/learning-paths/page";
import AdminCoursesPage from "@/app/(dashboard)/admin/courses/page";
import AdminMentorsPage from "@/app/(dashboard)/admin/mentors/page";
import AdminDocumentsPage from "@/app/(dashboard)/admin/documents/page";
import AdminAnalyticsPage from "@/app/(dashboard)/admin/analytics/page";

// Mock ProtectedRoute to just render children
jest.mock("@/components/auth", () => ({
  ProtectedRoute: ({ children }: { children: React.ReactNode }) => <>{children}</>,
}));

describe("Admin Users Page", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it("renders page title", async () => {
    render(<AdminUsersPage />);
    await waitFor(() => {
      expect(screen.getByText(/User Management/i)).toBeInTheDocument();
    });
  });

  it("displays user data after loading", async () => {
    render(<AdminUsersPage />);
    await waitFor(() => {
      expect(screen.getByText("John Doe")).toBeInTheDocument();
    });
  });

  it("shows search input", async () => {
    render(<AdminUsersPage />);
    await waitFor(() => {
      expect(screen.getByPlaceholderText(/Search users/i)).toBeInTheDocument();
    });
  });
});

describe("Admin Organizations Page", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it("renders page title", async () => {
    render(<AdminOrganizationsPage />);
    await waitFor(() => {
      expect(screen.getByText(/Organization Management/i)).toBeInTheDocument();
    });
  });

  it("displays tenant data after loading", async () => {
    render(<AdminOrganizationsPage />);
    await waitFor(() => {
      expect(screen.getByText("Acme Corp")).toBeInTheDocument();
    });
  });
});

describe("Admin Learning Paths Page", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it("renders page title", async () => {
    render(<AdminLearningPathsPage />);
    await waitFor(() => {
      expect(screen.getByText(/Learning Path Management/i)).toBeInTheDocument();
    });
  });

  it("displays learning path data after loading", async () => {
    render(<AdminLearningPathsPage />);
    await waitFor(() => {
      expect(screen.getByText("Full Stack Development")).toBeInTheDocument();
    });
  });

  it("shows search input", async () => {
    render(<AdminLearningPathsPage />);
    await waitFor(() => {
      expect(screen.getByPlaceholderText(/Search learning paths/i)).toBeInTheDocument();
    });
  });
});

describe("Admin Courses Page", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it("renders page title", async () => {
    render(<AdminCoursesPage />);
    await waitFor(() => {
      expect(screen.getByText(/Course Management/i)).toBeInTheDocument();
    });
  });

  it("displays course data after loading", async () => {
    render(<AdminCoursesPage />);
    await waitFor(() => {
      expect(screen.getByText("React Fundamentals")).toBeInTheDocument();
    });
  });

  it("shows search input", async () => {
    render(<AdminCoursesPage />);
    await waitFor(() => {
      expect(screen.getByPlaceholderText(/Search courses/i)).toBeInTheDocument();
    });
  });
});

describe("Admin Mentors Page", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it("renders page title", async () => {
    render(<AdminMentorsPage />);
    await waitFor(() => {
      expect(screen.getByText(/Mentor Management/i)).toBeInTheDocument();
    });
  });

  it("displays mentor data after loading", async () => {
    render(<AdminMentorsPage />);
    await waitFor(() => {
      expect(screen.getByText("Sarah Johnson")).toBeInTheDocument();
    });
  });

  it("shows search input", async () => {
    render(<AdminMentorsPage />);
    await waitFor(() => {
      expect(screen.getByPlaceholderText(/Search mentors/i)).toBeInTheDocument();
    });
  });
});

describe("Admin Documents Page", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it("renders page title", async () => {
    render(<AdminDocumentsPage />);
    await waitFor(() => {
      expect(screen.getByText(/Document Management/i)).toBeInTheDocument();
    });
  });

  it("displays document data after loading", async () => {
    render(<AdminDocumentsPage />);
    await waitFor(() => {
      expect(screen.getByText("Company Handbook")).toBeInTheDocument();
    });
  });

  it("shows document stats", async () => {
    render(<AdminDocumentsPage />);
    await waitFor(() => {
      expect(screen.getByText("50")).toBeInTheDocument(); // total_documents
    });
  });

  it("shows search input", async () => {
    render(<AdminDocumentsPage />);
    await waitFor(() => {
      expect(screen.getByPlaceholderText(/Search documents/i)).toBeInTheDocument();
    });
  });
});

describe("Admin Analytics Page", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it("renders page title", async () => {
    render(<AdminAnalyticsPage />);
    await waitFor(() => {
      expect(screen.getByText(/Reports & Analytics/i)).toBeInTheDocument();
    });
  });

  it("displays learning progress section", async () => {
    render(<AdminAnalyticsPage />);
    await waitFor(() => {
      expect(screen.getByText(/Learning Progress/i)).toBeInTheDocument();
    });
  });

  it("shows engagement metrics", async () => {
    render(<AdminAnalyticsPage />);
    await waitFor(() => {
      expect(screen.getByText(/User Engagement/i)).toBeInTheDocument();
    });
  });

  it("shows mentor activity section", async () => {
    render(<AdminAnalyticsPage />);
    await waitFor(() => {
      expect(screen.getByText(/Mentor Activity/i)).toBeInTheDocument();
    });
  });

  it("displays refresh button", async () => {
    render(<AdminAnalyticsPage />);
    await waitFor(() => {
      expect(screen.getByText(/Refresh/i)).toBeInTheDocument();
    });
  });
});
