import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import SettingsPage from "@/app/(dashboard)/settings/page";
import { useAuthStore } from "@/stores";
import { userService } from "@/services/userService";

const mockPush = jest.fn();

jest.mock("next/navigation", () => ({
  useRouter: () => ({
    push: mockPush,
  }),
}));

jest.mock("@/stores", () => ({
  useAuthStore: jest.fn(),
}));

jest.mock("@/services/userService", () => ({
  userService: {
    changePassword: jest.fn(),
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

const mockLogout = jest.fn().mockResolvedValue(undefined);

const mockAuthStore = {
  user: mockUser,
  isAuthenticated: true,
  isLoading: false,
  error: null,
  logout: mockLogout,
};

describe("SettingsPage", () => {
  beforeEach(() => {
    jest.clearAllMocks();
    (useAuthStore as unknown as jest.Mock).mockReturnValue(mockAuthStore);
  });

  describe("Tab Navigation", () => {
    it("displays all settings tabs", () => {
      render(<SettingsPage />);

      expect(screen.getByRole("button", { name: /security/i })).toBeInTheDocument();
      expect(screen.getByRole("button", { name: /notifications/i })).toBeInTheDocument();
      expect(screen.getByRole("button", { name: /account/i })).toBeInTheDocument();
    });

    it("defaults to security tab", () => {
      render(<SettingsPage />);

      expect(screen.getByRole("heading", { name: /change password/i })).toBeInTheDocument();
    });

    it("switches to notifications tab on click", async () => {
      const user = userEvent.setup();
      render(<SettingsPage />);

      await user.click(screen.getByRole("button", { name: /notifications/i }));

      expect(screen.getByText("Notification Preferences")).toBeInTheDocument();
    });

    it("switches to account tab on click", async () => {
      const user = userEvent.setup();
      render(<SettingsPage />);

      await user.click(screen.getByRole("button", { name: /account/i }));

      expect(screen.getByText("Account Information")).toBeInTheDocument();
    });
  });

  describe("Security Tab - Password Change", () => {
    it("displays password change form", () => {
      render(<SettingsPage />);

      const currentPasswordInput = document.getElementById("current_password");
      const newPasswordInput = document.getElementById("new_password");
      const confirmPasswordInput = document.getElementById("confirm_password");

      expect(currentPasswordInput).toBeInTheDocument();
      expect(newPasswordInput).toBeInTheDocument();
      expect(confirmPasswordInput).toBeInTheDocument();
    });

    it("displays API not implemented warning", () => {
      render(<SettingsPage />);

      expect(screen.getByText(/pending backend implementation/i)).toBeInTheDocument();
    });

    it("validates password length", async () => {
      const user = userEvent.setup();
      render(<SettingsPage />);

      const currentPassword = document.getElementById("current_password") as HTMLInputElement;
      const newPassword = document.getElementById("new_password") as HTMLInputElement;
      const confirmPassword = document.getElementById("confirm_password") as HTMLInputElement;

      await user.type(currentPassword, "oldpass123");
      await user.type(newPassword, "short");
      await user.type(confirmPassword, "short");

      await user.click(screen.getByRole("button", { name: /change password/i }));

      await waitFor(() => {
        expect(screen.getByText(/new password must be at least 8 characters/i)).toBeInTheDocument();
      });
    });

    it("validates password confirmation match", async () => {
      const user = userEvent.setup();
      render(<SettingsPage />);

      const currentPassword = document.getElementById("current_password") as HTMLInputElement;
      const newPassword = document.getElementById("new_password") as HTMLInputElement;
      const confirmPassword = document.getElementById("confirm_password") as HTMLInputElement;

      await user.type(currentPassword, "oldpass123");
      await user.type(newPassword, "newpassword1");
      await user.type(confirmPassword, "newpassword2");

      await user.click(screen.getByRole("button", { name: /change password/i }));

      await waitFor(() => {
        expect(screen.getByText(/passwords do not match/i)).toBeInTheDocument();
      });
    });

    it("validates new password is different from current", async () => {
      render(<SettingsPage />);

      const currentPassword = document.getElementById("current_password") as HTMLInputElement;
      const newPassword = document.getElementById("new_password") as HTMLInputElement;
      const confirmPassword = document.getElementById("confirm_password") as HTMLInputElement;
      const form = currentPassword.closest("form") as HTMLFormElement;

      fireEvent.change(currentPassword, { target: { name: "current_password", value: "samepassword123" } });
      fireEvent.change(newPassword, { target: { name: "new_password", value: "samepassword123" } });
      fireEvent.change(confirmPassword, { target: { name: "confirm_password", value: "samepassword123" } });

      fireEvent.submit(form);

      await waitFor(() => {
        expect(screen.getByText(/must be different from current/i)).toBeInTheDocument();
      });
    });

    it("calls changePassword service on valid submission", async () => {
      (userService.changePassword as jest.Mock).mockResolvedValue({ message: "Success" });

      render(<SettingsPage />);

      const currentPassword = document.getElementById("current_password") as HTMLInputElement;
      const newPassword = document.getElementById("new_password") as HTMLInputElement;
      const confirmPassword = document.getElementById("confirm_password") as HTMLInputElement;
      const form = currentPassword.closest("form") as HTMLFormElement;

      fireEvent.change(currentPassword, { target: { name: "current_password", value: "oldpassword" } });
      fireEvent.change(newPassword, { target: { name: "new_password", value: "newpassword123" } });
      fireEvent.change(confirmPassword, { target: { name: "confirm_password", value: "newpassword123" } });

      fireEvent.submit(form);

      await waitFor(() => {
        expect(userService.changePassword).toHaveBeenCalledWith({
          current_password: "oldpassword",
          new_password: "newpassword123",
          confirm_password: "newpassword123",
        });
      });
    });

    it("displays error on password change failure", async () => {
      (userService.changePassword as jest.Mock).mockRejectedValue(
        new Error("Password change API not implemented")
      );

      render(<SettingsPage />);

      const currentPassword = document.getElementById("current_password") as HTMLInputElement;
      const newPassword = document.getElementById("new_password") as HTMLInputElement;
      const confirmPassword = document.getElementById("confirm_password") as HTMLInputElement;
      const form = currentPassword.closest("form") as HTMLFormElement;

      fireEvent.change(currentPassword, { target: { name: "current_password", value: "oldpassword" } });
      fireEvent.change(newPassword, { target: { name: "new_password", value: "newpassword123" } });
      fireEvent.change(confirmPassword, { target: { name: "confirm_password", value: "newpassword123" } });

      fireEvent.submit(form);

      await waitFor(() => {
        expect(screen.getByText(/not implemented/i)).toBeInTheDocument();
      });
    });
  });

  describe("Notifications Tab", () => {
    it("displays notification toggle switches", async () => {
      const user = userEvent.setup();
      render(<SettingsPage />);

      await user.click(screen.getByRole("button", { name: /notifications/i }));

      expect(screen.getByText("Email Notifications")).toBeInTheDocument();
      expect(screen.getByText("Assignment Reminders")).toBeInTheDocument();
      expect(screen.getByText("Course Updates")).toBeInTheDocument();
      expect(screen.getByText("Mentor Messages")).toBeInTheDocument();
    });

    it("toggles notification settings", async () => {
      const user = userEvent.setup();
      render(<SettingsPage />);

      await user.click(screen.getByRole("button", { name: /notifications/i }));

      const switches = screen.getAllByRole("switch");
      expect(switches.length).toBe(4);

      await user.click(switches[0]);

      expect(switches[0]).toHaveAttribute("aria-checked", "false");
    });

    it("displays API pending warning", async () => {
      const user = userEvent.setup();
      render(<SettingsPage />);

      await user.click(screen.getByRole("button", { name: /notifications/i }));

      expect(screen.getByText(/stored locally/i)).toBeInTheDocument();
    });
  });

  describe("Account Tab", () => {
    it("displays account information", async () => {
      const user = userEvent.setup();
      render(<SettingsPage />);

      await user.click(screen.getByRole("button", { name: /account/i }));

      expect(screen.getByText("john@example.com")).toBeInTheDocument();
      expect(screen.getByText("@johndoe")).toBeInTheDocument();
      expect(screen.getByText("Active")).toBeInTheDocument();
      expect(screen.getByText("Verified")).toBeInTheDocument();
    });

    it("displays inactive status when user is inactive", async () => {
      (useAuthStore as unknown as jest.Mock).mockReturnValue({
        ...mockAuthStore,
        user: { ...mockUser, is_active: false },
      });

      const user = userEvent.setup();
      render(<SettingsPage />);

      await user.click(screen.getByRole("button", { name: /account/i }));

      expect(screen.getByText("Inactive")).toBeInTheDocument();
    });

    it("displays pending verification when not verified", async () => {
      (useAuthStore as unknown as jest.Mock).mockReturnValue({
        ...mockAuthStore,
        user: { ...mockUser, is_verified: false },
      });

      const user = userEvent.setup();
      render(<SettingsPage />);

      await user.click(screen.getByRole("button", { name: /account/i }));

      expect(screen.getByText("Pending")).toBeInTheDocument();
    });

    it("displays sign out button", async () => {
      const user = userEvent.setup();
      render(<SettingsPage />);

      await user.click(screen.getByRole("button", { name: /account/i }));

      expect(screen.getByRole("button", { name: /sign out/i })).toBeInTheDocument();
    });

    it("calls logout and redirects on sign out", async () => {
      const user = userEvent.setup();
      render(<SettingsPage />);

      await user.click(screen.getByRole("button", { name: /account/i }));
      await user.click(screen.getByRole("button", { name: /sign out/i }));

      await waitFor(() => {
        expect(mockLogout).toHaveBeenCalled();
        expect(mockPush).toHaveBeenCalledWith("/login");
      });
    });
  });

  describe("Page Header", () => {
    it("displays page title and description", () => {
      render(<SettingsPage />);

      expect(screen.getByText("Account Settings")).toBeInTheDocument();
      expect(screen.getByText(/manage your account preferences/i)).toBeInTheDocument();
    });
  });
});
