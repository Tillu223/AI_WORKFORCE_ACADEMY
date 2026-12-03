import React from "react";
import { render, screen } from "@testing-library/react";
import "@testing-library/jest-dom";
import {
  MentorWelcomeHeader,
  MentoringOverview,
  MyTrainees,
  TraineeProgressMonitoring,
  AssignmentReviews,
  MentorFeedbackSection,
  EscalationsSupport,
  RecentMentoringActivity,
} from "@/components/mentor";
import type {
  MentorDashboardStats,
  TraineeInfo,
  PendingAssignmentReview,
  MentorFeedback,
  SupportRequest,
  MentorActivity,
} from "@/types/mentor";

// Mock useAuthStore
const mockUser = {
  id: 1,
  email: "mentor@test.com",
  first_name: "John",
  last_name: "Doe",
  full_name: "John Doe",
  role: "mentor",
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

describe("MentorWelcomeHeader", () => {
  it("renders greeting with user name", () => {
    render(<MentorWelcomeHeader isLoading={false} />);
    expect(screen.getByText(/John/)).toBeInTheDocument();
  });

  it("displays welcome message", () => {
    render(<MentorWelcomeHeader isLoading={false} />);
    expect(screen.getByText(/Welcome to your mentor dashboard/)).toBeInTheDocument();
  });

  it("shows loading state", () => {
    render(<MentorWelcomeHeader isLoading={true} />);
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });
});

describe("MentoringOverview", () => {
  const mockStats: MentorDashboardStats = {
    total_trainees: 5,
    active_trainees: 3,
    pending_evaluations: 2,
    assignments_to_review: 4,
  };

  it("renders all stat cards", () => {
    render(<MentoringOverview stats={mockStats} isLoading={false} />);
    expect(screen.getByText("5")).toBeInTheDocument();
    expect(screen.getByText("3")).toBeInTheDocument();
    expect(screen.getByText("2")).toBeInTheDocument();
    expect(screen.getByText("4")).toBeInTheDocument();
  });

  it("shows loading skeletons when loading", () => {
    render(<MentoringOverview stats={mockStats} isLoading={true} />);
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });

  it("shows warning when no trainees assigned", () => {
    const emptyStats: MentorDashboardStats = {
      total_trainees: 0,
      active_trainees: 0,
      pending_evaluations: 0,
      assignments_to_review: 0,
    };
    render(<MentoringOverview stats={emptyStats} isLoading={false} />);
    expect(screen.getByText(/No trainees are currently assigned/i)).toBeInTheDocument();
  });

  it("renders stat card labels", () => {
    render(<MentoringOverview stats={mockStats} isLoading={false} />);
    expect(screen.getByText("Assigned Trainees")).toBeInTheDocument();
    expect(screen.getByText("Active Trainees")).toBeInTheDocument();
    expect(screen.getByText("Pending Evaluations")).toBeInTheDocument();
    expect(screen.getByText("Assignments to Review")).toBeInTheDocument();
  });
});

describe("MyTrainees", () => {
  const mockTrainees: TraineeInfo[] = [
    {
      id: 1,
      user_id: 101,
      full_name: "Alice Smith",
      email: "alice@test.com",
      avatar_url: null,
      department: "Engineering",
      assigned_at: "2024-01-15T00:00:00Z",
      is_active: true,
      progress_summary: {
        enrolled_paths: 2,
        completed_courses: 5,
        pending_assignments: 3,
        average_score: 85,
      },
    },
    {
      id: 2,
      user_id: 102,
      full_name: "Bob Johnson",
      email: "bob@test.com",
      avatar_url: null,
      department: "Marketing",
      assigned_at: "2024-02-01T00:00:00Z",
      is_active: true,
      progress_summary: {
        enrolled_paths: 1,
        completed_courses: 3,
        pending_assignments: 1,
        average_score: 92,
      },
    },
  ];

  it("renders trainee list", () => {
    render(<MyTrainees trainees={mockTrainees} isLoading={false} />);
    expect(screen.getByText("Alice Smith")).toBeInTheDocument();
    expect(screen.getByText("Bob Johnson")).toBeInTheDocument();
  });

  it("displays trainee department", () => {
    render(<MyTrainees trainees={mockTrainees} isLoading={false} />);
    expect(screen.getByText(/Engineering/)).toBeInTheDocument();
    expect(screen.getByText(/Marketing/)).toBeInTheDocument();
  });

  it("shows empty state when no trainees", () => {
    render(<MyTrainees trainees={[]} isLoading={false} />);
    expect(screen.getByText(/No trainees assigned/i)).toBeInTheDocument();
  });

  it("shows loading state", () => {
    render(<MyTrainees trainees={[]} isLoading={true} />);
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });
});

describe("TraineeProgressMonitoring", () => {
  const mockTrainees: TraineeInfo[] = [
    {
      id: 1,
      user_id: 101,
      full_name: "Alice Smith",
      email: "alice@test.com",
      avatar_url: null,
      department: "Engineering",
      assigned_at: "2024-01-15T00:00:00Z",
      is_active: true,
      progress_summary: {
        enrolled_paths: 2,
        completed_courses: 5,
        pending_assignments: 3,
        average_score: 85,
      },
    },
  ];

  it("renders progress section", () => {
    render(<TraineeProgressMonitoring trainees={mockTrainees} isLoading={false} />);
    expect(screen.getByText("Alice Smith")).toBeInTheDocument();
  });

  it("displays average score", () => {
    render(<TraineeProgressMonitoring trainees={mockTrainees} isLoading={false} />);
    expect(screen.getByText("85%")).toBeInTheDocument();
  });

  it("shows empty state when no data", () => {
    render(<TraineeProgressMonitoring trainees={[]} isLoading={false} />);
    expect(screen.getByText(/No progress data/i)).toBeInTheDocument();
  });
});

describe("AssignmentReviews", () => {
  const mockReviews: PendingAssignmentReview[] = [
    {
      id: 1,
      assignment_id: 10,
      assignment_title: "Project Report",
      trainee_id: 101,
      trainee_name: "Alice Smith",
      submitted_at: "2024-03-01T10:00:00Z",
      due_date: "2024-03-05T23:59:59Z",
      is_late: false,
      max_score: 100,
    },
    {
      id: 2,
      assignment_id: 11,
      assignment_title: "Code Review Task",
      trainee_id: 102,
      trainee_name: "Bob Johnson",
      submitted_at: "2024-03-06T10:00:00Z",
      due_date: "2024-03-05T23:59:59Z",
      is_late: true,
      max_score: 50,
    },
  ];

  it("renders pending reviews", () => {
    render(<AssignmentReviews reviews={mockReviews} isLoading={false} />);
    expect(screen.getByText("Project Report")).toBeInTheDocument();
    expect(screen.getByText("Code Review Task")).toBeInTheDocument();
  });

  it("shows trainee names", () => {
    render(<AssignmentReviews reviews={mockReviews} isLoading={false} />);
    expect(screen.getByText("Alice Smith")).toBeInTheDocument();
    expect(screen.getByText("Bob Johnson")).toBeInTheDocument();
  });

  it("shows empty state when no reviews", () => {
    render(<AssignmentReviews reviews={[]} isLoading={false} />);
    expect(screen.getByText(/No pending reviews/i)).toBeInTheDocument();
  });
});

describe("MentorFeedbackSection", () => {
  const mockFeedback: MentorFeedback[] = [
    {
      id: 1,
      trainee_id: 101,
      trainee_name: "Alice Smith",
      mentor_id: 1,
      mentor_name: "John Doe",
      content: "Great progress on the latest assignment!",
      feedback_type: "progress",
      is_private: false,
      created_at: "2024-03-01T10:00:00Z",
    },
    {
      id: 2,
      trainee_id: 102,
      trainee_name: "Bob Johnson",
      mentor_id: 1,
      mentor_name: "John Doe",
      content: "Consider focusing more on documentation.",
      feedback_type: "recommendation",
      is_private: true,
      created_at: "2024-02-28T15:00:00Z",
    },
  ];

  it("renders feedback history", () => {
    render(<MentorFeedbackSection feedbackHistory={mockFeedback} isLoading={false} />);
    expect(screen.getByText(/Great progress/)).toBeInTheDocument();
    expect(screen.getByText(/Consider focusing/)).toBeInTheDocument();
  });

  it("shows trainee names", () => {
    render(<MentorFeedbackSection feedbackHistory={mockFeedback} isLoading={false} />);
    expect(screen.getByText("Alice Smith")).toBeInTheDocument();
    expect(screen.getByText("Bob Johnson")).toBeInTheDocument();
  });

  it("shows empty state when no feedback", () => {
    render(<MentorFeedbackSection feedbackHistory={[]} isLoading={false} />);
    expect(screen.getByText(/No Feedback Yet/i)).toBeInTheDocument();
  });

  it("shows loading state", () => {
    render(<MentorFeedbackSection feedbackHistory={[]} isLoading={true} />);
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });
});

describe("EscalationsSupport", () => {
  const mockRequests: SupportRequest[] = [
    {
      id: 1,
      trainee_id: 101,
      trainee_name: "Alice Smith",
      subject: "Need help with module 5",
      description: "I'm stuck on the final project requirements.",
      status: "open",
      priority: "medium",
      created_at: "2024-03-01T10:00:00Z",
      resolved_at: null,
    },
    {
      id: 2,
      trainee_id: 102,
      trainee_name: "Bob Johnson",
      subject: "Technical issue with platform",
      description: "Cannot access course materials.",
      status: "in_progress",
      priority: "high",
      created_at: "2024-02-28T15:00:00Z",
      resolved_at: null,
    },
  ];

  it("renders support requests", () => {
    render(<EscalationsSupport supportRequests={mockRequests} isLoading={false} />);
    expect(screen.getByText("Need help with module 5")).toBeInTheDocument();
    expect(screen.getByText("Technical issue with platform")).toBeInTheDocument();
  });

  it("shows priority badges", () => {
    render(<EscalationsSupport supportRequests={mockRequests} isLoading={false} />);
    expect(screen.getByText("medium")).toBeInTheDocument();
    expect(screen.getByText("high")).toBeInTheDocument();
  });

  it("shows trainee names", () => {
    render(<EscalationsSupport supportRequests={mockRequests} isLoading={false} />);
    expect(screen.getByText("Alice Smith")).toBeInTheDocument();
    expect(screen.getByText("Bob Johnson")).toBeInTheDocument();
  });

  it("shows empty state when no requests", () => {
    render(<EscalationsSupport supportRequests={[]} isLoading={false} />);
    expect(screen.getByText(/No Open Escalations/i)).toBeInTheDocument();
  });
});

describe("RecentMentoringActivity", () => {
  const mockActivity: MentorActivity[] = [
    {
      id: 1,
      type: "feedback_given",
      description: "Provided feedback to Alice Smith",
      timestamp: "2024-03-01T10:00:00Z",
      metadata: { trainee_id: 101 },
    },
    {
      id: 2,
      type: "trainee_assigned",
      description: "New trainee Bob Johnson assigned",
      timestamp: "2024-02-28T15:00:00Z",
      metadata: { trainee_id: 102 },
    },
  ];

  it("renders activity timeline", () => {
    render(<RecentMentoringActivity activities={mockActivity} isLoading={false} />);
    expect(screen.getByText(/Provided feedback to Alice/)).toBeInTheDocument();
    expect(screen.getByText(/New trainee Bob Johnson/)).toBeInTheDocument();
  });

  it("shows Recent Activity title", () => {
    render(<RecentMentoringActivity activities={mockActivity} isLoading={false} />);
    expect(screen.getByText("Recent Activity")).toBeInTheDocument();
  });

  it("shows empty state when no activity", () => {
    render(<RecentMentoringActivity activities={[]} isLoading={false} />);
    expect(screen.getByText(/No recent activity/i)).toBeInTheDocument();
  });

  it("shows loading state", () => {
    render(<RecentMentoringActivity activities={[]} isLoading={true} />);
    const skeletons = document.querySelectorAll(".animate-pulse");
    expect(skeletons.length).toBeGreaterThan(0);
  });
});
