import { renderHook, act } from "@testing-library/react";
import { useAuthStore } from "@/stores/authStore";

const mockUser = {
  id: 1,
  email: "test@example.com",
  username: "testuser",
  full_name: "Test User",
  department: "Engineering",
  is_active: true,
  is_verified: true,
  tenant_id: 1,
  roles: [{ id: 1, name: "trainee", description: "Trainee role" }],
  created_at: "2024-01-01T00:00:00Z",
  updated_at: "2024-01-01T00:00:00Z",
};

jest.mock("@/services/authService", () => ({
  authService: {
    login: jest.fn(),
    logout: jest.fn(),
    getCurrentUser: jest.fn(),
    isAuthenticated: jest.fn(),
  },
}));

const { authService } = require("@/services/authService");

describe("useAuthStore", () => {
  beforeEach(() => {
    jest.clearAllMocks();
    const { result } = renderHook(() => useAuthStore());
    act(() => {
      useAuthStore.setState({
        user: null,
        isAuthenticated: false,
        isLoading: false,
        error: null,
      });
    });
  });

  describe("login", () => {
    it("should login successfully and set user", async () => {
      authService.login.mockResolvedValue({
        access_token: "test_token",
        refresh_token: "test_refresh",
        token_type: "bearer",
      });
      authService.getCurrentUser.mockResolvedValue(mockUser);

      const { result } = renderHook(() => useAuthStore());

      await act(async () => {
        await result.current.login({ email: "test@example.com", password: "password" });
      });

      expect(result.current.user).toEqual(mockUser);
      expect(result.current.isAuthenticated).toBe(true);
      expect(result.current.isLoading).toBe(false);
    });

    it("should set error on login failure", async () => {
      authService.login.mockRejectedValue(new Error("Invalid credentials"));

      const { result } = renderHook(() => useAuthStore());

      await act(async () => {
        try {
          await result.current.login({ email: "test@example.com", password: "wrong" });
        } catch {
          // Expected to throw
        }
      });

      expect(result.current.user).toBeNull();
      expect(result.current.isAuthenticated).toBe(false);
      expect(result.current.error).toBe("Invalid credentials");
    });
  });

  describe("logout", () => {
    it("should clear user state on logout", async () => {
      authService.logout.mockResolvedValue(undefined);

      const { result } = renderHook(() => useAuthStore());

      act(() => {
        useAuthStore.setState({ user: mockUser, isAuthenticated: true });
      });

      await act(async () => {
        await result.current.logout();
      });

      expect(result.current.user).toBeNull();
      expect(result.current.isAuthenticated).toBe(false);
    });
  });

  describe("hasRole", () => {
    it("should return true when user has the role", () => {
      const { result } = renderHook(() => useAuthStore());

      act(() => {
        useAuthStore.setState({ user: mockUser, isAuthenticated: true });
      });

      expect(result.current.hasRole("trainee")).toBe(true);
    });

    it("should return false when user does not have the role", () => {
      const { result } = renderHook(() => useAuthStore());

      act(() => {
        useAuthStore.setState({ user: mockUser, isAuthenticated: true });
      });

      expect(result.current.hasRole("admin")).toBe(false);
    });

    it("should be case insensitive", () => {
      const { result } = renderHook(() => useAuthStore());

      act(() => {
        useAuthStore.setState({ user: mockUser, isAuthenticated: true });
      });

      expect(result.current.hasRole("TRAINEE")).toBe(true);
      expect(result.current.hasRole("Trainee")).toBe(true);
    });
  });

  describe("getPrimaryRole", () => {
    it("should return admin as primary when user has admin role", () => {
      const adminUser = {
        ...mockUser,
        roles: [
          { id: 1, name: "admin", description: "Admin role" },
          { id: 2, name: "trainee", description: "Trainee role" },
        ],
      };

      const { result } = renderHook(() => useAuthStore());

      act(() => {
        useAuthStore.setState({ user: adminUser, isAuthenticated: true });
      });

      expect(result.current.getPrimaryRole()).toBe("admin");
    });

    it("should return mentor as primary when user has mentor role but not admin", () => {
      const mentorUser = {
        ...mockUser,
        roles: [
          { id: 1, name: "mentor", description: "Mentor role" },
          { id: 2, name: "trainee", description: "Trainee role" },
        ],
      };

      const { result } = renderHook(() => useAuthStore());

      act(() => {
        useAuthStore.setState({ user: mentorUser, isAuthenticated: true });
      });

      expect(result.current.getPrimaryRole()).toBe("mentor");
    });

    it("should return trainee when user only has trainee role", () => {
      const { result } = renderHook(() => useAuthStore());

      act(() => {
        useAuthStore.setState({ user: mockUser, isAuthenticated: true });
      });

      expect(result.current.getPrimaryRole()).toBe("trainee");
    });

    it("should return null when user is not logged in", () => {
      const { result } = renderHook(() => useAuthStore());

      expect(result.current.getPrimaryRole()).toBeNull();
    });
  });

  describe("restoreSession", () => {
    beforeEach(() => {
      Object.defineProperty(window, "localStorage", {
        value: {
          getItem: jest.fn(),
          setItem: jest.fn(),
          removeItem: jest.fn(),
        },
        writable: true,
      });
    });

    it("should restore session when valid token exists", async () => {
      (window.localStorage.getItem as jest.Mock).mockReturnValue("valid_token");
      authService.getCurrentUser.mockResolvedValue(mockUser);

      const { result } = renderHook(() => useAuthStore());

      await act(async () => {
        await result.current.restoreSession();
      });

      expect(result.current.user).toEqual(mockUser);
      expect(result.current.isAuthenticated).toBe(true);
      expect(result.current.isLoading).toBe(false);
    });

    it("should clear state when no token exists", async () => {
      (window.localStorage.getItem as jest.Mock).mockReturnValue(null);

      const { result } = renderHook(() => useAuthStore());

      await act(async () => {
        await result.current.restoreSession();
      });

      expect(result.current.user).toBeNull();
      expect(result.current.isAuthenticated).toBe(false);
      expect(result.current.isLoading).toBe(false);
    });

    it("should clear tokens when getCurrentUser fails", async () => {
      (window.localStorage.getItem as jest.Mock).mockReturnValue("invalid_token");
      authService.getCurrentUser.mockRejectedValue(new Error("Unauthorized"));

      const { result } = renderHook(() => useAuthStore());

      await act(async () => {
        await result.current.restoreSession();
      });

      expect(window.localStorage.removeItem).toHaveBeenCalledWith("access_token");
      expect(window.localStorage.removeItem).toHaveBeenCalledWith("refresh_token");
      expect(result.current.user).toBeNull();
      expect(result.current.isAuthenticated).toBe(false);
    });
  });
});
