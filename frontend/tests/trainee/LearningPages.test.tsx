import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useAuthStore } from "@/stores";
import { learningService } from "@/services/learningService";

jest.mock("@/stores", () => ({
  useAuthStore: jest.fn(),
}));

jest.mock("@/services/learningService", () => ({
  learningService: {
    getLearningPaths: jest.fn(),
    getLearningPath: jest.fn(),
    getCourses: jest.fn(),
    getCourse: jest.fn(),
    getAssignments: jest.fn(),
    getAssignment: jest.fn(),
    getAssessments: jest.fn(),
    getAssessment: jest.fn(),
    getAssessmentQuestions: jest.fn(),
    submitAssignment: jest.fn(),
    submitAssessment: jest.fn(),
    getEnrolledCourses: jest.fn(),
  },
}));

jest.mock("next/navigation", () => ({
  useRouter: () => ({
    push: jest.fn(),
    back: jest.fn(),
  }),
  useParams: () => ({
    id: "1",
  }),
}));

const mockUser = {
  id: 1,
  email: "trainee@example.com",
  username: "trainee1",
  full_name: "Test Trainee",
  department: "Engineering",
  is_active: true,
  is_verified: true,
  tenant_id: 1,
  roles: [{ id: 1, name: "trainee", description: "Trainee role" }],
};

const mockAuthStore = {
  user: mockUser,
  isAuthenticated: true,
  isLoading: false,
  error: null,
};

const mockLearningPath = {
  id: 1,
  title: "Python Developer Path",
  description: "Learn Python from basics to advanced",
  is_published: true,
  estimated_duration_weeks: 12,
  courses: [
    {
      id: 1,
      title: "Python Basics",
      description: "Introduction to Python",
      is_published: true,
      estimated_hours: 10,
      sequence_order: 1,
    },
    {
      id: 2,
      title: "Python Advanced",
      description: "Advanced Python concepts",
      is_published: true,
      estimated_hours: 15,
      sequence_order: 2,
    },
  ],
};

const mockCourse = {
  id: 1,
  title: "Python Basics",
  description: "Introduction to Python programming",
  is_published: true,
  estimated_hours: 10,
  tenant_id: 1,
  modules: [
    {
      id: 1,
      title: "Getting Started",
      description: "Setup and first program",
      sequence_order: 1,
      lessons: [
        {
          id: 1,
          title: "Installing Python",
          sequence_order: 1,
          duration_minutes: 15,
        },
        {
          id: 2,
          title: "Hello World",
          sequence_order: 2,
          duration_minutes: 10,
        },
      ],
    },
  ],
};

const mockAssignment = {
  id: 1,
  title: "Build a Calculator",
  description: "Create a simple calculator in Python",
  instructions: "Use basic operators to build a calculator",
  due_date: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString(),
  max_score: 100,
  is_published: true,
  course_id: 1,
};

const mockAssessment = {
  id: 1,
  title: "Python Basics Quiz",
  description: "Test your knowledge of Python basics",
  time_limit_minutes: 30,
  passing_score: 70,
  max_attempts: 3,
  is_published: true,
  course_id: 1,
};

const mockQuestions = [
  {
    id: 1,
    question_text: "What is Python?",
    question_type: "multiple_choice",
    options: ["A programming language", "A snake", "A car", "A food"],
    points: 10,
    order: 1,
  },
  {
    id: 2,
    question_text: "Python is statically typed.",
    question_type: "true_false",
    points: 5,
    order: 2,
  },
];

describe("Trainee Learning Pages", () => {
  beforeEach(() => {
    jest.clearAllMocks();
    (useAuthStore as unknown as jest.Mock).mockReturnValue(mockAuthStore);
  });

  describe("AssignmentsPage", () => {
    beforeEach(() => {
      (learningService.getAssignments as jest.Mock).mockResolvedValue([
        mockAssignment,
        {
          ...mockAssignment,
          id: 2,
          title: "Data Analysis Project",
          due_date: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
        },
      ]);
    });

    it("displays assignments list page title", async () => {
      const AssignmentsPage = (await import("@/app/(dashboard)/trainee/assignments/page")).default;
      render(<AssignmentsPage />);

      await waitFor(() => {
        expect(screen.getByText("Assignments")).toBeInTheDocument();
      });
    });

    it("shows assignment cards with due date info", async () => {
      const AssignmentsPage = (await import("@/app/(dashboard)/trainee/assignments/page")).default;
      render(<AssignmentsPage />);

      await waitFor(() => {
        expect(screen.getByText("Build a Calculator")).toBeInTheDocument();
        expect(screen.getByText("Data Analysis Project")).toBeInTheDocument();
      });
    });

    it("shows overdue badge for past due assignments", async () => {
      const AssignmentsPage = (await import("@/app/(dashboard)/trainee/assignments/page")).default;
      render(<AssignmentsPage />);

      await waitFor(() => {
        expect(screen.getByText("Overdue")).toBeInTheDocument();
      });
    });

    it("displays stats cards", async () => {
      const AssignmentsPage = (await import("@/app/(dashboard)/trainee/assignments/page")).default;
      render(<AssignmentsPage />);

      await waitFor(() => {
        expect(screen.getByText("Total Assignments")).toBeInTheDocument();
        expect(screen.getByText("Due Soon")).toBeInTheDocument();
      });
    });

    it("displays login message when user is not authenticated", async () => {
      (useAuthStore as unknown as jest.Mock).mockReturnValue({
        ...mockAuthStore,
        user: null,
      });

      const AssignmentsPage = (await import("@/app/(dashboard)/trainee/assignments/page")).default;
      render(<AssignmentsPage />);

      expect(screen.getByText(/please log in/i)).toBeInTheDocument();
    });
  });

  describe("AssignmentDetailPage", () => {
    beforeEach(() => {
      (learningService.getAssignment as jest.Mock).mockResolvedValue(mockAssignment);
    });

    it("displays assignment details", async () => {
      const AssignmentDetailPage = (await import("@/app/(dashboard)/trainee/assignments/[id]/page")).default;
      render(<AssignmentDetailPage />);

      await waitFor(() => {
        expect(screen.getByText("Build a Calculator")).toBeInTheDocument();
        expect(screen.getByText(/create a simple calculator/i)).toBeInTheDocument();
      });
    });

    it("shows max score", async () => {
      const AssignmentDetailPage = (await import("@/app/(dashboard)/trainee/assignments/[id]/page")).default;
      render(<AssignmentDetailPage />);

      await waitFor(() => {
        expect(screen.getByText("100 pts")).toBeInTheDocument();
      });
    });

    it("displays submission textarea", async () => {
      const AssignmentDetailPage = (await import("@/app/(dashboard)/trainee/assignments/[id]/page")).default;
      render(<AssignmentDetailPage />);

      await waitFor(() => {
        expect(screen.getByPlaceholderText(/enter your answer/i)).toBeInTheDocument();
      });
    });

    it("submit button is disabled when textarea is empty", async () => {
      const AssignmentDetailPage = (await import("@/app/(dashboard)/trainee/assignments/[id]/page")).default;
      render(<AssignmentDetailPage />);

      await waitFor(() => {
        const submitButton = screen.getByRole("button", { name: /submit assignment/i });
        expect(submitButton).toBeDisabled();
      });
    });
  });

  describe("AssessmentsPage", () => {
    beforeEach(() => {
      (learningService.getCourses as jest.Mock).mockResolvedValue([mockCourse]);
      (learningService.getAssessments as jest.Mock).mockResolvedValue([mockAssessment]);
    });

    it("displays assessments page title", async () => {
      const AssessmentsPage = (await import("@/app/(dashboard)/trainee/assessments/page")).default;
      render(<AssessmentsPage />);

      await waitFor(() => {
        expect(screen.getByText("Quizzes & Assessments")).toBeInTheDocument();
      });
    });

    it("shows assessment cards", async () => {
      const AssessmentsPage = (await import("@/app/(dashboard)/trainee/assessments/page")).default;
      render(<AssessmentsPage />);

      await waitFor(() => {
        expect(screen.getByText("Python Basics Quiz")).toBeInTheDocument();
      });
    });

    it("displays time limit and passing score", async () => {
      const AssessmentsPage = (await import("@/app/(dashboard)/trainee/assessments/page")).default;
      render(<AssessmentsPage />);

      await waitFor(() => {
        expect(screen.getByText(/30 minutes/i)).toBeInTheDocument();
        expect(screen.getByText(/70%/i)).toBeInTheDocument();
      });
    });

    it("shows Start Quiz button", async () => {
      const AssessmentsPage = (await import("@/app/(dashboard)/trainee/assessments/page")).default;
      render(<AssessmentsPage />);

      await waitFor(() => {
        expect(screen.getByRole("button", { name: /start quiz/i })).toBeInTheDocument();
      });
    });
  });

  describe("AssessmentTakePage", () => {
    beforeEach(() => {
      (learningService.getAssessment as jest.Mock).mockResolvedValue(mockAssessment);
      (learningService.getAssessmentQuestions as jest.Mock).mockResolvedValue(mockQuestions);
    });

    it("displays assessment intro screen", async () => {
      const AssessmentTakePage = (await import("@/app/(dashboard)/trainee/assessments/[id]/page")).default;
      render(<AssessmentTakePage />);

      await waitFor(() => {
        expect(screen.getByText("Python Basics Quiz")).toBeInTheDocument();
        expect(screen.getByRole("button", { name: /start quiz/i })).toBeInTheDocument();
      });
    });

    it("shows assessment info cards", async () => {
      const AssessmentTakePage = (await import("@/app/(dashboard)/trainee/assessments/[id]/page")).default;
      render(<AssessmentTakePage />);

      await waitFor(() => {
        expect(screen.getByText("30")).toBeInTheDocument();
        expect(screen.getByText("Minutes")).toBeInTheDocument();
        expect(screen.getByText("70%")).toBeInTheDocument();
        expect(screen.getByText("To Pass")).toBeInTheDocument();
        expect(screen.getByText("3")).toBeInTheDocument();
        expect(screen.getByText("Attempts")).toBeInTheDocument();
      });
    });

    it("displays before you begin instructions", async () => {
      const AssessmentTakePage = (await import("@/app/(dashboard)/trainee/assessments/[id]/page")).default;
      render(<AssessmentTakePage />);

      await waitFor(() => {
        expect(screen.getByText("Before you begin:")).toBeInTheDocument();
      });
    });

    it("starts quiz and shows questions when clicking start", async () => {
      const user = userEvent.setup();
      const AssessmentTakePage = (await import("@/app/(dashboard)/trainee/assessments/[id]/page")).default;
      render(<AssessmentTakePage />);

      await waitFor(() => {
        expect(screen.getByRole("button", { name: /start quiz/i })).toBeInTheDocument();
      });

      await user.click(screen.getByRole("button", { name: /start quiz/i }));

      await waitFor(() => {
        expect(screen.getByText("What is Python?")).toBeInTheDocument();
      });
    });

    it("shows answer options for multiple choice questions", async () => {
      const user = userEvent.setup();
      const AssessmentTakePage = (await import("@/app/(dashboard)/trainee/assessments/[id]/page")).default;
      render(<AssessmentTakePage />);

      await waitFor(() => {
        expect(screen.getByRole("button", { name: /start quiz/i })).toBeInTheDocument();
      });

      await user.click(screen.getByRole("button", { name: /start quiz/i }));

      await waitFor(() => {
        expect(screen.getByText("A programming language")).toBeInTheDocument();
        expect(screen.getByText("A snake")).toBeInTheDocument();
      });
    });
  });

  describe("CoursesPage", () => {
    beforeEach(() => {
      (learningService.getCourses as jest.Mock).mockResolvedValue([mockCourse]);
    });

    it("displays courses page title", async () => {
      const CoursesPage = (await import("@/app/(dashboard)/trainee/courses/page")).default;
      render(<CoursesPage />);

      await waitFor(() => {
        expect(screen.getByText("Course Catalog")).toBeInTheDocument();
      });
    });

    it("shows course cards", async () => {
      const CoursesPage = (await import("@/app/(dashboard)/trainee/courses/page")).default;
      render(<CoursesPage />);

      await waitFor(() => {
        expect(screen.getByText("Python Basics")).toBeInTheDocument();
      });
    });
  });

  describe("CourseDetailPage", () => {
    beforeEach(() => {
      (learningService.getCourse as jest.Mock).mockResolvedValue(mockCourse);
      (learningService.getAssessments as jest.Mock).mockResolvedValue([mockAssessment]);
    });

    it("displays course details", async () => {
      const CourseDetailPage = (await import("@/app/(dashboard)/trainee/courses/[id]/page")).default;
      render(<CourseDetailPage />);

      await waitFor(() => {
        expect(screen.getByText("Python Basics")).toBeInTheDocument();
        expect(screen.getByText(/introduction to python/i)).toBeInTheDocument();
      });
    });

    it("shows modules and lessons", async () => {
      const CourseDetailPage = (await import("@/app/(dashboard)/trainee/courses/[id]/page")).default;
      render(<CourseDetailPage />);

      await waitFor(() => {
        expect(screen.getByText("Getting Started")).toBeInTheDocument();
        expect(screen.getByText("Installing Python")).toBeInTheDocument();
        expect(screen.getByText("Hello World")).toBeInTheDocument();
      });
    });

    it("shows course assessments", async () => {
      const CourseDetailPage = (await import("@/app/(dashboard)/trainee/courses/[id]/page")).default;
      render(<CourseDetailPage />);

      await waitFor(() => {
        expect(screen.getByText("Quizzes & Assessments")).toBeInTheDocument();
        expect(screen.getByText("Python Basics Quiz")).toBeInTheDocument();
      });
    });
  });

  describe("LearningPathDetailPage", () => {
    beforeEach(() => {
      (learningService.getLearningPath as jest.Mock).mockResolvedValue(mockLearningPath);
    });

    it("displays learning path details", async () => {
      const LearningPathDetailPage = (await import("@/app/(dashboard)/trainee/learning-paths/[id]/page")).default;
      render(<LearningPathDetailPage />);

      await waitFor(() => {
        expect(screen.getByText("Python Developer Path")).toBeInTheDocument();
      });
    });

    it("shows courses in the learning path", async () => {
      const LearningPathDetailPage = (await import("@/app/(dashboard)/trainee/learning-paths/[id]/page")).default;
      render(<LearningPathDetailPage />);

      await waitFor(() => {
        expect(screen.getByText("Python Basics")).toBeInTheDocument();
        expect(screen.getByText("Python Advanced")).toBeInTheDocument();
      });
    });

    it("shows course count and total hours", async () => {
      const LearningPathDetailPage = (await import("@/app/(dashboard)/trainee/learning-paths/[id]/page")).default;
      render(<LearningPathDetailPage />);

      await waitFor(() => {
        expect(screen.getByText(/2 courses/i)).toBeInTheDocument();
        expect(screen.getByText(/25 hours/i)).toBeInTheDocument();
      });
    });
  });

  describe("MyLearningPage", () => {
    beforeEach(() => {
      (learningService.getLearningPaths as jest.Mock).mockResolvedValue([mockLearningPath]);
    });

    it("displays my learning page title", async () => {
      const MyLearningPage = (await import("@/app/(dashboard)/trainee/my-learning/page")).default;
      render(<MyLearningPage />);

      await waitFor(() => {
        expect(screen.getByText("My Learning")).toBeInTheDocument();
      });
    });

    it("shows available learning paths", async () => {
      const MyLearningPage = (await import("@/app/(dashboard)/trainee/my-learning/page")).default;
      render(<MyLearningPage />);

      await waitFor(() => {
        expect(screen.getByText("Python Developer Path")).toBeInTheDocument();
      });
    });
  });
});
