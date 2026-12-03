import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import ProfilePage from "@/app/(dashboard)/profile/page";
import { useAuthStore } from "@/stores";
import { userService } from "@/services/userService";

jest.mock("@/stores", () => ({
  useAuthStore: jest.fn(),
}));

jest.mock("@/services/userService", () => ({
  userService: {
    getCurrentUserProfile: jest.fn(),
    updateProfile: jest.fn(),
  },
}));

const mockUser = {
  id: 1,
  email: "john@example.com",
  username: "johndoe",
  full_name: "John Doe",
  department: "Engineering",
  is_active: true,
  is_verified: true,
  tenant_id: 1,
  roles: [{ id: 1, name: "trainee", description: "Trainee role" }],
  created_at: "2024-01-01T00:00:00Z",
  updated_at: "2024-06-01T00:00:00Z",
  last_login: "2024-06-15T10:30:00Z",
};

const mockAuthStore = {
  user: mockUser,
  isAuthenticated: true,
  isLoading: false,
  error: null,
  restoreSession: jest.fn().mockResolvedValue(undefined),
};

describe("ProfilePage", () => {
  beforeEach(() => {
    jest.clearAllMocks();
    (useAuthStore as unknown as jest.Mock).mockReturnValue(mockAuthStore);
  });

  it("displays user profile information", async () => {
    render(<ProfilePage />);

    await waitFor(() => {
      expect(screen.getByText("My Profile")).toBeInTheDocument();
    });

    expect(screen.getAllByText("John Doe").length).toBeGreaterThan(0);
    expect(screen.getAllByText("@johndoe").length).toBeGreaterThan(0);
    expect(screen.getByText("john@example.com")).toBeInTheDocument();
    expect(screen.getByText("Engineering")).toBeInTheDocument();
    expect(screen.getByText("Trainee")).toBeInTheDocument();
    expect(screen.getByText("Verified Account")).toBeInTheDocument();
  });

  it("displays loading skeleton while fetching profile", async () => {
    (useAuthStore as unknown as jest.Mock).mockReturnValue({
      ...mockAuthStore,
      user: null,
      restoreSession: jest.fn().mockImplementation(() => new Promise(() => {})),
    });

    render(<ProfilePage />);

    const skeletons = document.querySelectorAll('[class*="animate-pulse"]');
    expect(skeletons.length).toBeGreaterThan(0);
  });

  it("displays edit button and allows editing", async () => {
    const user = userEvent.setup();
    render(<ProfilePage />);

    await waitFor(() => {
      expect(screen.getByRole("button", { name: /edit profile/i })).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: /edit profile/i }));

    expect(screen.getByLabelText(/full name/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/department/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/bio/i)).toBeInTheDocument();
  });

  it("allows editing and saving profile", async () => {
    const user = userEvent.setup();
    (userService.updateProfile as jest.Mock).mockResolvedValue(mockUser);

    render(<ProfilePage />);

    await waitFor(() => {
      expect(screen.getByRole("button", { name: /edit profile/i })).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: /edit profile/i }));

    const nameInput = screen.getByLabelText(/full name/i);
    await user.clear(nameInput);
    await user.type(nameInput, "John Updated");

    await user.click(screen.getByRole("button", { name: /save changes/i }));

    await waitFor(() => {
      expect(userService.updateProfile).toHaveBeenCalledWith(1, expect.objectContaining({
        full_name: "John Updated",
      }));
    });
  });

  it("allows canceling edit mode", async () => {
    const user = userEvent.setup();
    render(<ProfilePage />);

    await waitFor(() => {
      expect(screen.getByRole("button", { name: /edit profile/i })).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: /edit profile/i }));

    const nameInput = screen.getByLabelText(/full name/i);
    await user.clear(nameInput);
    await user.type(nameInput, "Changed Name");

    await user.click(screen.getByRole("button", { name: /cancel/i }));

    await waitFor(() => {
      expect(screen.queryByLabelText(/full name/i)).not.toBeInTheDocument();
    });

    expect(screen.getAllByText("John Doe").length).toBeGreaterThan(0);
  });

  it("displays error message on save failure", async () => {
    const user = userEvent.setup();
    (userService.updateProfile as jest.Mock).mockRejectedValue(new Error("Failed"));

    render(<ProfilePage />);

    await waitFor(() => {
      expect(screen.getByRole("button", { name: /edit profile/i })).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: /edit profile/i }));
    await user.click(screen.getByRole("button", { name: /save changes/i }));

    await waitFor(() => {
      expect(screen.getByText(/failed to update profile/i)).toBeInTheDocument();
    });
  });

  it("displays user roles with correct badges", async () => {
    (useAuthStore as unknown as jest.Mock).mockReturnValue({
      ...mockAuthStore,
      user: {
        ...mockUser,
        roles: [
          { id: 1, name: "admin", description: "Admin role" },
          { id: 2, name: "mentor", description: "Mentor role" },
        ],
      },
    });

    render(<ProfilePage />);

    await waitFor(() => {
      expect(screen.getByText("Admin")).toBeInTheDocument();
      expect(screen.getByText("Mentor")).toBeInTheDocument();
    });
  });

  it("displays 'not found' message when user is null after loading", async () => {
    (useAuthStore as unknown as jest.Mock).mockReturnValue({
      ...mockAuthStore,
      user: null,
      restoreSession: jest.fn().mockResolvedValue(undefined),
    });

    render(<ProfilePage />);

    await waitFor(() => {
      expect(screen.getByText("Profile Not Found")).toBeInTheDocument();
    });
  });

  it("shows email and username as non-editable fields", async () => {
    const user = userEvent.setup();
    render(<ProfilePage />);

    await waitFor(() => {
      expect(screen.getByRole("button", { name: /edit profile/i })).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: /edit profile/i }));

    expect(screen.getByText("Email cannot be changed")).toBeInTheDocument();
    expect(screen.getByText("Username cannot be changed")).toBeInTheDocument();
  });

  it("displays member since date", async () => {
    render(<ProfilePage />);

    await waitFor(() => {
      expect(screen.getByText(/member since/i)).toBeInTheDocument();
    });

    expect(screen.getByText(/january 1, 2024/i)).toBeInTheDocument();
  });
});
