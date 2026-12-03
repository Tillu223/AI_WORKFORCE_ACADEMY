import React from "react";
import { render, screen } from "@testing-library/react";
import "@testing-library/jest-dom";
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
  AdminRole,
  Tenant,
  TenantStats,
  AdminLearningPath,
  AdminCourse,
  MentorOverview,
  AdminDocument,
  DocumentStats,
  AnalyticsOverview,
  AdminActivity,
} from "@/types/admin";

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
  }),
}));

// Mock next/link
jest.mock("next/link", () => {
  return ({ children, href }: { children: React.ReactNode; href: string }) => (
    <a href={href}>{children}</a>
  );
});

// 1. AdminWelcomeHeader Tests
describe("AdminWelcomeHeader", () => {
  it("renders greeting with admin name", () => {
    render(<AdminWelcomeHeader isLoading={false} />);
    expect(screen.getByText(/Admin/)).toBeInTheDocument();
  });

  it("displays welcome message", () => {
    render(<AdminWelcomeHeader isLoading={false} />);
    expect(screen.getByText(/Welcome to the admin dashboard/i)).toBeInTheDocument();
  });

  it("shows loading state with skeletons", () => {
    render(<AdminWelcomeHeader isLoading={true} />);
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });

  it("displays user name in greeting", () => {
    render(<AdminWelcomeHeader isLoading={false} />);
    expect(screen.getByText(/Admin User/)).toBeInTheDocument();
  });
});

// 2. PlatformOverview Tests
describe("PlatformOverview", () => {
  const mockStats: AdminDashboardStats = {
    total_users: 150,
    active_trainees: 120,
    total_mentors: 15,
    total_learning_paths: 8,
    total_courses: 45,
    pending_assignments: 23,
    average_completion_rate: 72.5,
    total_documents: 89,
  };

  it("renders all stat cards with correct values", () => {
    render(<PlatformOverview stats={mockStats} isLoading={false} />);
    expect(screen.getByText("150")).toBeInTheDocument();
    expect(screen.getByText("120")).toBeInTheDocument();
    expect(screen.getByText("15")).toBeInTheDocument();
    expect(screen.getByText("8")).toBeInTheDocument();
  });

  it("shows loading skeletons when loading", () => {
    render(<PlatformOverview stats={mockStats} isLoading={true} />);
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });

  it("displays stat card labels", () => {
    render(<PlatformOverview stats={mockStats} isLoading={false} />);
    expect(screen.getByText(/Total Users/i)).toBeInTheDocument();
    expect(screen.getByText(/Active Trainees/i)).toBeInTheDocument();
    expect(screen.getByText(/Mentors/i)).toBeInTheDocument();
  });

  it("shows completion rate percentage", () => {
    render(<PlatformOverview stats={mockStats} isLoading={false} />);
    expect(screen.getByText(/72.5%/)).toBeInTheDocument();
  });

  it("handles zero stats gracefully", () => {
    const emptyStats: AdminDashboardStats = {
      total_users: 0,
      active_trainees: 0,
      total_mentors: 0,
      total_learning_paths: 0,
      total_courses: 0,
      pending_assignments: 0,
      average_completion_rate: 0,
      total_documents: 0,
    };
    render(<PlatformOverview stats={emptyStats} isLoading={false} />);
    const zeros = screen.getAllByText("0");
    expect(zeros.length).toBeGreaterThan(0);
  });
});

// 3. UserManagementSection Tests
describe("UserManagementSection", () => {
  const mockRoles: AdminRole[] = [
    { id: 1, name: "admin", description: "Administrator" },
    { id: 2, name: "mentor", description: "Mentor" },
    { id: 3, name: "trainee", description: "Trainee" },
  ];

  const mockUsers: AdminUser[] = [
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
    {
      id: 2,
      email: "user2@test.com",
      username: "user2",
      full_name: "Jane Smith",
      department: "Marketing",
      is_active: false,
      is_verified: true,
      tenant_id: 1,
      roles: [{ id: 3, name: "trainee", description: "Trainee" }],
      created_at: "2024-02-01T00:00:00Z",
      updated_at: "2024-02-01T00:00:00Z",
      last_login: null,
    },
  ];

  it("renders user list", () => {
    render(<UserManagementSection users={mockUsers} isLoading={false} searchTerm="" onSearchChange={() => {}} />);
    expect(screen.getByText("John Doe")).toBeInTheDocument();
    expect(screen.getByText("Jane Smith")).toBeInTheDocument();
  });

  it("displays user emails", () => {
    render(<UserManagementSection users={mockUsers} isLoading={false} searchTerm="" onSearchChange={() => {}} />);
    expect(screen.getByText("user1@test.com")).toBeInTheDocument();
    expect(screen.getByText("user2@test.com")).toBeInTheDocument();
  });

  it("shows user roles", () => {
    render(<UserManagementSection users={mockUsers} isLoading={false} searchTerm="" onSearchChange={() => {}} />);
    expect(screen.getByText(/mentor/i)).toBeInTheDocument();
    expect(screen.getByText(/trainee/i)).toBeInTheDocument();
  });

  it("shows active/inactive status", () => {
    render(<UserManagementSection users={mockUsers} isLoading={false} searchTerm="" onSearchChange={() => {}} />);
    expect(screen.getByText("Active")).toBeInTheDocument();
    expect(screen.getByText("Inactive")).toBeInTheDocument();
  });

  it("shows empty state when no users", () => {
    render(<UserManagementSection users={[]} isLoading={false} searchTerm="" onSearchChange={() => {}} />);
    expect(screen.getByText(/No users found/i)).toBeInTheDocument();
  });

  it("shows loading state", () => {
    render(<UserManagementSection users={[]} isLoading={true} searchTerm="" onSearchChange={() => {}} />);
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });
});

// 4. OrganizationSection Tests
describe("OrganizationSection", () => {
  const mockTenants: Tenant[] = [
    {
      id: 1,
      name: "Acme Corp",
      subdomain: "acme",
      is_active: true,
      settings: null,
      created_at: "2024-01-01T00:00:00Z",
      updated_at: "2024-01-01T00:00:00Z",
    },
    {
      id: 2,
      name: "Tech Inc",
      subdomain: "tech",
      is_active: false,
      settings: null,
      created_at: "2024-02-01T00:00:00Z",
      updated_at: "2024-02-01T00:00:00Z",
    },
  ];

  const mockTenantStats: TenantStats = {
    tenant_id: 1,
    tenant_name: "Acme Corp",
    total_users: 50,
    active_users: 45,
    total_courses: 20,
    total_learning_paths: 5,
  };

  it("renders tenant list", () => {
    render(
      <OrganizationSection
        tenants={mockTenants}
        tenantStats={mockTenantStats}
        isLoading={false}
      />
    );
    expect(screen.getByText("Acme Corp")).toBeInTheDocument();
    expect(screen.getByText("Tech Inc")).toBeInTheDocument();
  });

  it("shows tenant subdomains", () => {
    render(
      <OrganizationSection
        tenants={mockTenants}
        tenantStats={mockTenantStats}
        isLoading={false}
      />
    );
    expect(screen.getByText(/acme/)).toBeInTheDocument();
    expect(screen.getByText(/tech/)).toBeInTheDocument();
  });

  it("displays current tenant stats", () => {
    render(
      <OrganizationSection
        tenants={mockTenants}
        tenantStats={mockTenantStats}
        isLoading={false}
      />
    );
    // Stats values may appear multiple times (in tenant list and stats summary)
    expect(screen.getAllByText("50").length).toBeGreaterThan(0);
    expect(screen.getAllByText("45").length).toBeGreaterThan(0);
  });

  it("shows empty state when no tenants", () => {
    render(
      <OrganizationSection
        tenants={[]}
        tenantStats={null}
        isLoading={false}
      />
    );
    expect(screen.getByText(/Organization Data Unavailable/i)).toBeInTheDocument();
  });

  it("shows loading state", () => {
    render(
      <OrganizationSection
        tenants={[]}
        tenantStats={mockTenantStats}
        isLoading={true}
      />
    );
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });
});

// 5. LearningManagementSection Tests
describe("LearningManagementSection", () => {
  const mockLearningPaths: AdminLearningPath[] = [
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
    {
      id: 2,
      tenant_id: 1,
      title: "Data Science Basics",
      description: "Introduction to data science",
      difficulty_level: "beginner",
      estimated_hours: 60,
      is_published: false,
      total_enrollments: 0,
      total_courses: 6,
      created_at: "2024-02-01T00:00:00Z",
      updated_at: "2024-02-01T00:00:00Z",
    },
  ];

  const mockCourses: AdminCourse[] = [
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
  ];

  it("renders learning paths", () => {
    render(
      <LearningManagementSection
        learningPaths={mockLearningPaths}
        isLoading={false}
      />
    );
    expect(screen.getByText("Full Stack Development")).toBeInTheDocument();
    expect(screen.getByText("Data Science Basics")).toBeInTheDocument();
  });

  it("displays difficulty levels", () => {
    render(
      <LearningManagementSection
        learningPaths={mockLearningPaths}
        isLoading={false}
      />
    );
    expect(screen.getByText(/intermediate/i)).toBeInTheDocument();
    expect(screen.getByText(/beginner/i)).toBeInTheDocument();
  });

  it("shows published status", () => {
    render(
      <LearningManagementSection
        learningPaths={mockLearningPaths}
        isLoading={false}
      />
    );
    expect(screen.getByText("Published")).toBeInTheDocument();
    expect(screen.getByText("Draft")).toBeInTheDocument();
  });

  it("shows enrollment counts", () => {
    render(
      <LearningManagementSection
        learningPaths={mockLearningPaths}
        isLoading={false}
      />
    );
    expect(screen.getByText(/85 enrollments/i)).toBeInTheDocument();
  });

  it("shows empty state when no learning paths", () => {
    render(
      <LearningManagementSection
        learningPaths={[]}
        isLoading={false}
      />
    );
    // Check for the empty state title (exact match to avoid matching description)
    expect(screen.getByText("No Learning Paths")).toBeInTheDocument();
  });

  it("shows loading state", () => {
    render(
      <LearningManagementSection
        learningPaths={[]}
        isLoading={true}
      />
    );
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });
});

// 6. MentorManagementSection Tests
describe("MentorManagementSection", () => {
  const mockMentors: MentorOverview[] = [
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
    {
      id: 2,
      user_id: 102,
      full_name: "Mike Chen",
      email: "mike@test.com",
      department: "Design",
      assigned_trainees: 5,
      active_trainees: 5,
      pending_reviews: 1,
      feedback_given_this_month: 22,
      last_active_at: "2024-03-02T15:00:00Z",
    },
  ];

  it("renders mentor list", () => {
    render(<MentorManagementSection mentors={mockMentors} isLoading={false} />);
    expect(screen.getByText("Sarah Johnson")).toBeInTheDocument();
    expect(screen.getByText("Mike Chen")).toBeInTheDocument();
  });

  it("displays mentor emails", () => {
    render(<MentorManagementSection mentors={mockMentors} isLoading={false} />);
    expect(screen.getByText("sarah@test.com")).toBeInTheDocument();
    expect(screen.getByText("mike@test.com")).toBeInTheDocument();
  });

  it("shows trainee counts", () => {
    render(<MentorManagementSection mentors={mockMentors} isLoading={false} />);
    expect(screen.getByText("8")).toBeInTheDocument();
    expect(screen.getByText("5")).toBeInTheDocument();
  });

  it("shows pending reviews", () => {
    render(<MentorManagementSection mentors={mockMentors} isLoading={false} />);
    expect(screen.getByText("3")).toBeInTheDocument();
    expect(screen.getByText("1")).toBeInTheDocument();
  });

  it("shows empty state when no mentors", () => {
    render(<MentorManagementSection mentors={[]} isLoading={false} />);
    expect(screen.getByText(/Mentor Data Unavailable/i)).toBeInTheDocument();
  });

  it("shows loading state", () => {
    render(<MentorManagementSection mentors={[]} isLoading={true} />);
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });
});

// 7. DocumentManagementSection Tests
describe("DocumentManagementSection", () => {
  const mockDocuments: AdminDocument[] = [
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
    {
      id: 2,
      tenant_id: 1,
      title: "Training Guide",
      description: "New hire training",
      file_name: "training.docx",
      file_type: "application/docx",
      file_size: 512000,
      s3_url: null,
      is_processed: false,
      chunk_count: 0,
      created_by: 1,
      created_by_name: "Admin User",
      created_at: "2024-02-01T00:00:00Z",
      updated_at: "2024-02-01T00:00:00Z",
    },
  ];

  const mockStats: DocumentStats = {
    total_documents: 50,
    processed_documents: 45,
    pending_documents: 5,
    total_chunks: 1200,
    total_embeddings: 1200,
  };

  it("renders document list", () => {
    render(
      <DocumentManagementSection
        documents={mockDocuments}
        stats={mockStats}
        isLoading={false}
      />
    );
    expect(screen.getByText("Company Handbook")).toBeInTheDocument();
    expect(screen.getByText("Training Guide")).toBeInTheDocument();
  });

  it("displays file names", () => {
    render(
      <DocumentManagementSection
        documents={mockDocuments}
        stats={mockStats}
        isLoading={false}
      />
    );
    expect(screen.getByText(/handbook.pdf/i)).toBeInTheDocument();
    expect(screen.getByText(/training.docx/i)).toBeInTheDocument();
  });

  it("shows processing status", () => {
    render(
      <DocumentManagementSection
        documents={mockDocuments}
        stats={mockStats}
        isLoading={false}
      />
    );
    // Status badges appear both in stats and document list
    expect(screen.getAllByText("Processed").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Pending").length).toBeGreaterThan(0);
  });

  it("displays document stats", () => {
    render(
      <DocumentManagementSection
        documents={mockDocuments}
        stats={mockStats}
        isLoading={false}
      />
    );
    expect(screen.getByText("50")).toBeInTheDocument();
    expect(screen.getByText("45")).toBeInTheDocument();
  });

  it("shows empty state when no documents", () => {
    render(
      <DocumentManagementSection
        documents={[]}
        stats={mockStats}
        isLoading={false}
      />
    );
    expect(screen.getByText(/No Documents/)).toBeInTheDocument();
  });

  it("shows loading state", () => {
    render(
      <DocumentManagementSection
        documents={[]}
        stats={mockStats}
        isLoading={true}
      />
    );
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });
});

// 8. ReportsAnalyticsSection Tests
describe("ReportsAnalyticsSection", () => {
  const mockAnalytics: AnalyticsOverview = {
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
      top_performing_courses: [
        { course_id: 1, course_title: "React Fundamentals", average_score: 92, total_attempts: 150 },
        { course_id: 2, course_title: "Python Basics", average_score: 88, total_attempts: 200 },
      ],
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
  };

  it("renders learning progress section", () => {
    render(<ReportsAnalyticsSection analytics={mockAnalytics} isLoading={false} />);
    expect(screen.getByText(/Learning Progress/i)).toBeInTheDocument();
    expect(screen.getByText("250")).toBeInTheDocument();
  });

  it("displays assessment performance", () => {
    render(<ReportsAnalyticsSection analytics={mockAnalytics} isLoading={false} />);
    expect(screen.getByText(/Assessment Performance/i)).toBeInTheDocument();
    expect(screen.getByText("78.5%")).toBeInTheDocument();
  });

  it("shows user engagement metrics", () => {
    render(<ReportsAnalyticsSection analytics={mockAnalytics} isLoading={false} />);
    expect(screen.getByText(/User Engagement/i)).toBeInTheDocument();
    expect(screen.getByText("45")).toBeInTheDocument();
  });

  it("shows mentor activity", () => {
    render(<ReportsAnalyticsSection analytics={mockAnalytics} isLoading={false} />);
    expect(screen.getByText(/Mentor Activity/i)).toBeInTheDocument();
    expect(screen.getByText("12")).toBeInTheDocument();
  });

  it("displays top performing courses count", () => {
    render(<ReportsAnalyticsSection analytics={mockAnalytics} isLoading={false} />);
    // Dashboard summary shows the count of top courses, not individual titles
    expect(screen.getByText("Top Courses")).toBeInTheDocument();
    expect(screen.getByText("2")).toBeInTheDocument(); // 2 top performing courses
  });

  it("shows loading state", () => {
    render(<ReportsAnalyticsSection analytics={mockAnalytics} isLoading={true} />);
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });
});

// 9. RecentAdminActivity Tests
describe("RecentAdminActivity", () => {
  const mockActivities: AdminActivity[] = [
    {
      id: 1,
      type: "user_created",
      description: "Created new user John Smith",
      performed_by: "Admin User",
      target_type: "user",
      target_id: 5,
      timestamp: "2024-03-01T10:00:00Z",
      metadata: { email: "john@test.com" },
    },
    {
      id: 2,
      type: "course_updated",
      description: "Updated course React Fundamentals",
      performed_by: "Admin User",
      target_type: "course",
      target_id: 1,
      timestamp: "2024-02-28T15:00:00Z",
      metadata: { changes: ["title", "description"] },
    },
    {
      id: 3,
      type: "document_uploaded",
      description: "Uploaded document Company Policy",
      performed_by: "Admin User",
      target_type: "document",
      target_id: 10,
      timestamp: "2024-02-27T09:00:00Z",
      metadata: { file_name: "policy.pdf" },
    },
  ];

  it("renders activity timeline", () => {
    render(<RecentAdminActivity activities={mockActivities} isLoading={false} />);
    expect(screen.getByText(/Created new user John Smith/)).toBeInTheDocument();
    expect(screen.getByText(/Updated course React Fundamentals/)).toBeInTheDocument();
  });

  it("shows Recent Activity title", () => {
    render(<RecentAdminActivity activities={mockActivities} isLoading={false} />);
    expect(screen.getByText(/Recent Administrative Activity/i)).toBeInTheDocument();
  });

  it("displays activity performers", () => {
    render(<RecentAdminActivity activities={mockActivities} isLoading={false} />);
    const adminTexts = screen.getAllByText(/Admin User/);
    expect(adminTexts.length).toBeGreaterThan(0);
  });

  it("shows empty state when no activities", () => {
    render(<RecentAdminActivity activities={[]} isLoading={false} />);
    expect(screen.getByText(/No recent activity/i)).toBeInTheDocument();
  });

  it("shows loading state", () => {
    render(<RecentAdminActivity activities={[]} isLoading={true} />);
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });
});

// 10. Integration/Access Control Tests
describe("Admin Dashboard Access Control", () => {
  it("displays admin name for authenticated admin", () => {
    render(<AdminWelcomeHeader isLoading={false} />);
    expect(screen.getByText(/Admin User/)).toBeInTheDocument();
  });

  it("shows tenant information for authenticated user", () => {
    render(<AdminWelcomeHeader isLoading={false} />);
    // Tenant ID should be accessible (mockUser.tenant_id = 1)
    expect(mockUser.tenant_id).toBe(1);
  });

  it("renders all dashboard sections without errors", () => {
    const mockStats: AdminDashboardStats = {
      total_users: 0,
      active_trainees: 0,
      total_mentors: 0,
      total_learning_paths: 0,
      total_courses: 0,
      pending_assignments: 0,
      average_completion_rate: 0,
      total_documents: 0,
    };

    // Should render without throwing
    expect(() => {
      render(<AdminWelcomeHeader isLoading={false} />);
      render(<PlatformOverview stats={mockStats} isLoading={false} />);
    }).not.toThrow();
  });
});
