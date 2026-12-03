import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import ChatPage from "@/app/(dashboard)/chat/page";
import { useAuthStore } from "@/stores";
import { chatService } from "@/services/learningService";

// Mock scrollIntoView
Element.prototype.scrollIntoView = jest.fn();

jest.mock("@/stores", () => ({
  useAuthStore: jest.fn(),
}));

jest.mock("@/services/learningService", () => ({
  chatService: {
    getSessions: jest.fn(),
    getSession: jest.fn(),
    createSession: jest.fn(),
    sendMessage: jest.fn(),
    closeSession: jest.fn(),
  },
}));

const mockUser = {
  id: 1,
  email: "trainee@example.com",
  username: "trainee1",
  full_name: "Test Trainee",
  tenant_id: 1,
  roles: [{ id: 3, name: "trainee", description: "Trainee role" }],
};

const mockTenant = {
  id: 1,
  name: "Test Tenant",
};

const mockSessions = [
  {
    id: 1,
    user_id: 1,
    title: "Chat about Python",
    context: null,
    is_active: true,
    lesson_id: null,
    total_messages: 4,
    created_at: "2024-06-01T10:00:00Z",
    updated_at: "2024-06-01T10:30:00Z",
  },
  {
    id: 2,
    user_id: 1,
    title: "Help with Assignment",
    context: null,
    is_active: true,
    lesson_id: null,
    total_messages: 2,
    created_at: "2024-06-02T14:00:00Z",
    updated_at: "2024-06-02T14:15:00Z",
  },
];

const mockSessionDetail = {
  id: 1,
  user_id: 1,
  title: "Chat about Python",
  context: null,
  is_active: true,
  lesson_id: null,
  total_messages: 4,
  created_at: "2024-06-01T10:00:00Z",
  updated_at: "2024-06-01T10:30:00Z",
  messages: [
    {
      id: 1,
      session_id: 1,
      role: "user" as const,
      content: "What is Python?",
      created_at: "2024-06-01T10:00:00Z",
    },
    {
      id: 2,
      session_id: 1,
      role: "assistant" as const,
      content: "Python is a high-level programming language known for its simplicity and readability.",
      created_at: "2024-06-01T10:00:05Z",
    },
  ],
};

const mockAuthStore = {
  user: mockUser,
  tenant: mockTenant,
  isAuthenticated: true,
  isLoading: false,
};

describe("ChatPage", () => {
  beforeEach(() => {
    jest.clearAllMocks();
    (useAuthStore as unknown as jest.Mock).mockReturnValue(mockAuthStore);
    (chatService.getSessions as jest.Mock).mockResolvedValue(mockSessions);
    (chatService.getSession as jest.Mock).mockResolvedValue(mockSessionDetail);
  });

  describe("Initial Load", () => {
    it("displays welcome message when no session selected", async () => {
      render(<ChatPage />);

      await waitFor(() => {
        expect(screen.getByText("Welcome to AI Chat")).toBeInTheDocument();
      });

      expect(screen.getByText(/Get instant answers/)).toBeInTheDocument();
      expect(screen.getByRole("button", { name: /start new chat/i })).toBeInTheDocument();
    });

    it("loads and displays chat sessions in sidebar", async () => {
      render(<ChatPage />);

      await waitFor(() => {
        expect(chatService.getSessions).toHaveBeenCalledWith(1, 1);
      });

      expect(screen.getByText("Chat about Python")).toBeInTheDocument();
      expect(screen.getByText("Help with Assignment")).toBeInTheDocument();
    });

    it("displays login message when user not authenticated", () => {
      (useAuthStore as unknown as jest.Mock).mockReturnValue({
        user: null,
        tenant: null,
        isAuthenticated: false,
      });

      render(<ChatPage />);

      expect(screen.getByText(/please log in/i)).toBeInTheDocument();
    });
  });

  describe("Session Selection", () => {
    it("loads session messages when session is selected", async () => {
      const user = userEvent.setup();
      render(<ChatPage />);

      await waitFor(() => {
        expect(screen.getByText("Chat about Python")).toBeInTheDocument();
      });

      await user.click(screen.getByText("Chat about Python"));

      await waitFor(() => {
        expect(chatService.getSession).toHaveBeenCalledWith(1);
      });

      expect(screen.getByText("What is Python?")).toBeInTheDocument();
      expect(screen.getByText(/Python is a high-level programming language/)).toBeInTheDocument();
    });
  });

  describe("New Session", () => {
    it("creates new session when clicking New Chat button", async () => {
      const newSession = {
        id: 3,
        user_id: 1,
        title: "New Chat",
        context: null,
        is_active: true,
        lesson_id: null,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      };

      (chatService.createSession as jest.Mock).mockResolvedValue(newSession);

      const user = userEvent.setup();
      render(<ChatPage />);

      await waitFor(() => {
        expect(screen.getByRole("button", { name: /^new chat$/i })).toBeInTheDocument();
      });

      await user.click(screen.getByRole("button", { name: /^new chat$/i }));

      await waitFor(() => {
        expect(chatService.createSession).toHaveBeenCalledWith(1, 1, "New Chat");
      });
    });

    it("shows empty message state for new session", async () => {
      const newSession = {
        id: 3,
        user_id: 1,
        title: "New Chat",
        context: null,
        is_active: true,
        lesson_id: null,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      };

      (chatService.createSession as jest.Mock).mockResolvedValue(newSession);

      const user = userEvent.setup();
      render(<ChatPage />);

      await waitFor(() => {
        expect(screen.getByRole("button", { name: /^new chat$/i })).toBeInTheDocument();
      });

      await user.click(screen.getByRole("button", { name: /^new chat$/i }));

      await waitFor(() => {
        expect(screen.getByText(/no messages yet/i)).toBeInTheDocument();
      });
    });
  });

  describe("Sending Messages", () => {
    it("sends message and displays AI response", async () => {
      const mockResponse = {
        session_id: 1,
        assistant_message: "Here is the AI response!",
        tokens_used: 50,
        source_documents: null,
      };

      (chatService.sendMessage as jest.Mock).mockResolvedValue(mockResponse);

      const user = userEvent.setup();
      render(<ChatPage />);

      await waitFor(() => {
        expect(screen.getByText("Chat about Python")).toBeInTheDocument();
      });

      await user.click(screen.getByText("Chat about Python"));

      await waitFor(() => {
        expect(screen.getByPlaceholderText(/ask me anything/i)).toBeInTheDocument();
      });

      const input = screen.getByPlaceholderText(/ask me anything/i);
      await user.type(input, "Tell me more about Python");
      await user.keyboard("{Enter}");

      await waitFor(() => {
        expect(chatService.sendMessage).toHaveBeenCalledWith(1, 1, {
          message: "Tell me more about Python",
          use_rag: false,
          temperature: 0.7,
        });
      });

      await waitFor(() => {
        expect(screen.getByText("Here is the AI response!")).toBeInTheDocument();
      });
    });

    it("displays source documents when RAG is used", async () => {
      const mockResponse = {
        session_id: 1,
        assistant_message: "Based on the documentation...",
        tokens_used: 100,
        source_documents: ["Company Handbook - Section 3.2", "Training Guide - Page 15"],
      };

      (chatService.sendMessage as jest.Mock).mockResolvedValue(mockResponse);

      const user = userEvent.setup();
      render(<ChatPage />);

      await waitFor(() => {
        expect(screen.getByText("Chat about Python")).toBeInTheDocument();
      });

      await user.click(screen.getByText("Chat about Python"));

      await waitFor(() => {
        expect(screen.getByPlaceholderText(/ask me anything/i)).toBeInTheDocument();
      });

      const ragCheckbox = screen.getByLabelText(/search company documents/i);
      await user.click(ragCheckbox);

      const input = screen.getByPlaceholderText(/ask me anything/i);
      await user.type(input, "What is the vacation policy?");
      await user.keyboard("{Enter}");

      await waitFor(() => {
        expect(chatService.sendMessage).toHaveBeenCalledWith(1, 1, {
          message: "What is the vacation policy?",
          use_rag: true,
          temperature: 0.7,
        });
      });

      await waitFor(() => {
        expect(screen.getByText(/sources from company documents/i)).toBeInTheDocument();
        expect(screen.getByText("Company Handbook - Section 3.2")).toBeInTheDocument();
        expect(screen.getByText("Training Guide - Page 15")).toBeInTheDocument();
      });
    });

    it("disables input while sending message", async () => {
      (chatService.sendMessage as jest.Mock).mockImplementation(
        () => new Promise((resolve) => setTimeout(resolve, 1000))
      );

      const user = userEvent.setup();
      render(<ChatPage />);

      await waitFor(() => {
        expect(screen.getByText("Chat about Python")).toBeInTheDocument();
      });

      await user.click(screen.getByText("Chat about Python"));

      await waitFor(() => {
        expect(screen.getByPlaceholderText(/ask me anything/i)).toBeInTheDocument();
      });

      const input = screen.getByPlaceholderText(/ask me anything/i);
      await user.type(input, "Test message");
      await user.keyboard("{Enter}");

      await waitFor(() => {
        expect(screen.getByPlaceholderText(/waiting for response/i)).toBeDisabled();
      });
    });
  });

  describe("Delete Session", () => {
    it("deletes session when delete button is clicked", async () => {
      (chatService.closeSession as jest.Mock).mockResolvedValue(undefined);

      const user = userEvent.setup();
      render(<ChatPage />);

      await waitFor(() => {
        expect(screen.getByText("Chat about Python")).toBeInTheDocument();
      });

      const deleteButtons = screen.getAllByTitle("Delete conversation");
      await user.click(deleteButtons[0]);

      await waitFor(() => {
        expect(chatService.closeSession).toHaveBeenCalledWith(1, 1);
      });
    });
  });

  describe("Error Handling", () => {
    it("displays error when session load fails", async () => {
      (chatService.getSessions as jest.Mock).mockRejectedValue(new Error("Network error"));

      render(<ChatPage />);

      await waitFor(() => {
        expect(screen.getByText(/failed to load chat sessions/i)).toBeInTheDocument();
      });
    });

    it("displays error when message send fails", async () => {
      (chatService.sendMessage as jest.Mock).mockRejectedValue(new Error("Send failed"));

      const user = userEvent.setup();
      render(<ChatPage />);

      await waitFor(() => {
        expect(screen.getByText("Chat about Python")).toBeInTheDocument();
      });

      await user.click(screen.getByText("Chat about Python"));

      await waitFor(() => {
        expect(screen.getByPlaceholderText(/ask me anything/i)).toBeInTheDocument();
      });

      const input = screen.getByPlaceholderText(/ask me anything/i);
      await user.type(input, "Test message");
      await user.keyboard("{Enter}");

      await waitFor(() => {
        expect(screen.getByText(/failed to send message/i)).toBeInTheDocument();
      });
    });
  });
});

describe("ChatPage - Security", () => {
  beforeEach(() => {
    jest.clearAllMocks();
    (useAuthStore as unknown as jest.Mock).mockReturnValue(mockAuthStore);
    (chatService.getSessions as jest.Mock).mockResolvedValue(mockSessions);
    (chatService.getSession as jest.Mock).mockResolvedValue(mockSessionDetail);
  });

  it("includes tenant_id in all API calls", async () => {
    const user = userEvent.setup();
    render(<ChatPage />);

    await waitFor(() => {
      expect(chatService.getSessions).toHaveBeenCalledWith(1, 1);
    });

    await waitFor(() => {
      expect(screen.getByText("Chat about Python")).toBeInTheDocument();
    });

    await user.click(screen.getByText("Chat about Python"));

    await waitFor(() => {
      expect(chatService.getSession).toHaveBeenCalledWith(1);
    });
  });

  it("includes user_id when creating sessions", async () => {
    const newSession = {
      id: 3,
      user_id: 1,
      title: "New Chat",
      context: null,
      is_active: true,
      lesson_id: null,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };

    (chatService.createSession as jest.Mock).mockResolvedValue(newSession);

    const user = userEvent.setup();
    render(<ChatPage />);

    await waitFor(() => {
      expect(screen.getByRole("button", { name: /^new chat$/i })).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: /^new chat$/i }));

    await waitFor(() => {
      expect(chatService.createSession).toHaveBeenCalledWith(
        expect.any(Number),
        1,
        expect.any(String)
      );
    });
  });

  it("does not expose other users sessions", async () => {
    render(<ChatPage />);

    await waitFor(() => {
      expect(chatService.getSessions).toHaveBeenCalledWith(mockUser.id, mockTenant.id);
    });
  });
});
