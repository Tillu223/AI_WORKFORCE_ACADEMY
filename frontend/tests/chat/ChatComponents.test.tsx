import { render, screen, fireEvent } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ChatMessage } from "@/components/chat/ChatMessage";
import { ChatInput } from "@/components/chat/ChatInput";
import { ChatSidebar } from "@/components/chat/ChatSidebar";
import { SourceDocuments } from "@/components/chat/SourceDocuments";

describe("ChatMessage", () => {
  const userMessage = {
    id: 1,
    session_id: 1,
    role: "user" as const,
    content: "Hello, I have a question",
    created_at: "2024-06-01T10:00:00Z",
  };

  const assistantMessage = {
    id: 2,
    session_id: 1,
    role: "assistant" as const,
    content: "Hello! I'd be happy to help you.",
    created_at: "2024-06-01T10:00:05Z",
  };

  it("renders user message with correct styling", () => {
    render(<ChatMessage message={userMessage} userName="John Doe" />);

    expect(screen.getByText("Hello, I have a question")).toBeInTheDocument();
  });

  it("renders assistant message with correct styling", () => {
    render(<ChatMessage message={assistantMessage} />);

    expect(screen.getByText("Hello! I'd be happy to help you.")).toBeInTheDocument();
    // Avatar shows initials - "AI" becomes "A" as the first letter
    expect(screen.getByText("A")).toBeInTheDocument();
  });

  it("displays formatted timestamp", () => {
    render(<ChatMessage message={userMessage} />);

    const timeElement = screen.getByText(/\d{1,2}:\d{2}/);
    expect(timeElement).toBeInTheDocument();
  });

  it("renders code blocks correctly", () => {
    const messageWithCode = {
      ...assistantMessage,
      content: "Here is some code:\n```python\nprint('Hello')\n```",
    };

    render(<ChatMessage message={messageWithCode} />);

    expect(screen.getByText("python")).toBeInTheDocument();
    expect(screen.getByText("print('Hello')")).toBeInTheDocument();
  });

  it("renders inline code correctly", () => {
    const messageWithInlineCode = {
      ...assistantMessage,
      content: "Use the `print()` function to display output.",
    };

    render(<ChatMessage message={messageWithInlineCode} />);

    expect(screen.getByText("print()")).toBeInTheDocument();
  });
});

describe("ChatInput", () => {
  it("renders input field and send button", () => {
    const mockOnSend = jest.fn();
    render(<ChatInput onSend={mockOnSend} />);

    expect(screen.getByPlaceholderText("Type your message...")).toBeInTheDocument();
    expect(screen.getByRole("button")).toBeInTheDocument();
  });

  it("calls onSend with message when clicking send button", async () => {
    const mockOnSend = jest.fn();
    const user = userEvent.setup();

    render(<ChatInput onSend={mockOnSend} />);

    const input = screen.getByPlaceholderText("Type your message...");
    await user.type(input, "Test message");
    await user.click(screen.getByRole("button"));

    expect(mockOnSend).toHaveBeenCalledWith("Test message", false);
  });

  it("calls onSend when pressing Enter", async () => {
    const mockOnSend = jest.fn();
    const user = userEvent.setup();

    render(<ChatInput onSend={mockOnSend} />);

    const input = screen.getByPlaceholderText("Type your message...");
    await user.type(input, "Test message");
    await user.keyboard("{Enter}");

    expect(mockOnSend).toHaveBeenCalledWith("Test message", false);
  });

  it("does not send on Shift+Enter (new line)", async () => {
    const mockOnSend = jest.fn();
    const user = userEvent.setup();

    render(<ChatInput onSend={mockOnSend} />);

    const input = screen.getByPlaceholderText("Type your message...");
    await user.type(input, "Test message");
    await user.keyboard("{Shift>}{Enter}{/Shift}");

    expect(mockOnSend).not.toHaveBeenCalled();
  });

  it("clears input after sending", async () => {
    const mockOnSend = jest.fn();
    const user = userEvent.setup();

    render(<ChatInput onSend={mockOnSend} />);

    const input = screen.getByPlaceholderText("Type your message...") as HTMLTextAreaElement;
    await user.type(input, "Test message");
    await user.click(screen.getByRole("button"));

    expect(input.value).toBe("");
  });

  it("disables input when disabled prop is true", () => {
    const mockOnSend = jest.fn();
    render(<ChatInput onSend={mockOnSend} disabled={true} />);

    expect(screen.getByPlaceholderText("Type your message...")).toBeDisabled();
  });

  it("does not send empty messages", async () => {
    const mockOnSend = jest.fn();
    const user = userEvent.setup();

    render(<ChatInput onSend={mockOnSend} />);

    await user.click(screen.getByRole("button"));

    expect(mockOnSend).not.toHaveBeenCalled();
  });

  it("shows RAG checkbox", () => {
    const mockOnSend = jest.fn();
    render(<ChatInput onSend={mockOnSend} />);

    expect(screen.getByLabelText(/search company documents/i)).toBeInTheDocument();
  });

  it("sends with useRag true when checkbox is checked", async () => {
    const mockOnSend = jest.fn();
    const user = userEvent.setup();

    render(<ChatInput onSend={mockOnSend} />);

    const checkbox = screen.getByLabelText(/search company documents/i);
    await user.click(checkbox);

    const input = screen.getByPlaceholderText("Type your message...");
    await user.type(input, "Test message");
    await user.click(screen.getByRole("button"));

    expect(mockOnSend).toHaveBeenCalledWith("Test message", true);
  });
});

describe("ChatSidebar", () => {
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

  it("renders session list", () => {
    render(
      <ChatSidebar
        sessions={mockSessions}
        currentSessionId={null}
        isLoading={false}
        onSelectSession={jest.fn()}
        onNewSession={jest.fn()}
        onDeleteSession={jest.fn()}
      />
    );

    expect(screen.getByText("Chat about Python")).toBeInTheDocument();
    expect(screen.getByText("Help with Assignment")).toBeInTheDocument();
  });

  it("displays New Chat button", () => {
    render(
      <ChatSidebar
        sessions={mockSessions}
        currentSessionId={null}
        isLoading={false}
        onSelectSession={jest.fn()}
        onNewSession={jest.fn()}
        onDeleteSession={jest.fn()}
      />
    );

    expect(screen.getByRole("button", { name: /new chat/i })).toBeInTheDocument();
  });

  it("calls onNewSession when New Chat button is clicked", async () => {
    const mockOnNewSession = jest.fn();
    const user = userEvent.setup();

    render(
      <ChatSidebar
        sessions={mockSessions}
        currentSessionId={null}
        isLoading={false}
        onSelectSession={jest.fn()}
        onNewSession={mockOnNewSession}
        onDeleteSession={jest.fn()}
      />
    );

    await user.click(screen.getByRole("button", { name: /new chat/i }));

    expect(mockOnNewSession).toHaveBeenCalled();
  });

  it("calls onSelectSession when session is clicked", async () => {
    const mockOnSelectSession = jest.fn();
    const user = userEvent.setup();

    render(
      <ChatSidebar
        sessions={mockSessions}
        currentSessionId={null}
        isLoading={false}
        onSelectSession={mockOnSelectSession}
        onNewSession={jest.fn()}
        onDeleteSession={jest.fn()}
      />
    );

    await user.click(screen.getByText("Chat about Python"));

    expect(mockOnSelectSession).toHaveBeenCalledWith(1);
  });

  it("highlights current session", () => {
    render(
      <ChatSidebar
        sessions={mockSessions}
        currentSessionId={1}
        isLoading={false}
        onSelectSession={jest.fn()}
        onNewSession={jest.fn()}
        onDeleteSession={jest.fn()}
      />
    );

    const sessionText = screen.getByText("Chat about Python");
    const selectedSession = sessionText.closest('[class*="cursor-pointer"]');
    expect(selectedSession).toHaveClass("bg-primary-100");
  });

  it("displays loading skeletons when loading", () => {
    render(
      <ChatSidebar
        sessions={[]}
        currentSessionId={null}
        isLoading={true}
        onSelectSession={jest.fn()}
        onNewSession={jest.fn()}
        onDeleteSession={jest.fn()}
      />
    );

    const skeletons = document.querySelectorAll('[class*="animate-pulse"]');
    expect(skeletons.length).toBeGreaterThan(0);
  });

  it("displays empty state when no sessions", () => {
    render(
      <ChatSidebar
        sessions={[]}
        currentSessionId={null}
        isLoading={false}
        onSelectSession={jest.fn()}
        onNewSession={jest.fn()}
        onDeleteSession={jest.fn()}
      />
    );

    expect(screen.getByText("No conversations yet")).toBeInTheDocument();
  });

  it("displays message count for sessions", () => {
    render(
      <ChatSidebar
        sessions={mockSessions}
        currentSessionId={null}
        isLoading={false}
        onSelectSession={jest.fn()}
        onNewSession={jest.fn()}
        onDeleteSession={jest.fn()}
      />
    );

    expect(screen.getByText("4 messages")).toBeInTheDocument();
    expect(screen.getByText("2 messages")).toBeInTheDocument();
  });

  it("calls onDeleteSession when delete button is clicked", async () => {
    const mockOnDeleteSession = jest.fn();
    const user = userEvent.setup();

    render(
      <ChatSidebar
        sessions={mockSessions}
        currentSessionId={null}
        isLoading={false}
        onSelectSession={jest.fn()}
        onNewSession={jest.fn()}
        onDeleteSession={mockOnDeleteSession}
      />
    );

    const deleteButtons = screen.getAllByTitle("Delete conversation");
    await user.click(deleteButtons[0]);

    expect(mockOnDeleteSession).toHaveBeenCalledWith(1);
  });
});

describe("SourceDocuments", () => {
  it("renders source documents list", () => {
    const sources = ["Document A - Page 1", "Document B - Section 2"];

    render(<SourceDocuments sources={sources} />);

    expect(screen.getByText("Sources from company documents")).toBeInTheDocument();
    expect(screen.getByText("Document A - Page 1")).toBeInTheDocument();
    expect(screen.getByText("Document B - Section 2")).toBeInTheDocument();
  });

  it("returns null when sources is empty", () => {
    const { container } = render(<SourceDocuments sources={[]} />);

    expect(container.firstChild).toBeNull();
  });

  it("returns null when sources is undefined", () => {
    const { container } = render(<SourceDocuments sources={undefined as unknown as string[]} />);

    expect(container.firstChild).toBeNull();
  });
});
