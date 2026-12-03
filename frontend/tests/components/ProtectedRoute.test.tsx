import { render, screen } from "@testing-library/react";
import { ProtectedRoute } from "@/components/auth/ProtectedRoute";
import { ROLES } from "@/lib/constants";

const mockReplace = jest.fn();
jest.mock("next/navigation", () => ({
  useRouter: () => ({
    replace: mockReplace,
    push: jest.fn(),
  }),
}));

const createMockStore = (overrides: {
  isLoading?: boolean;
  isAuthenticated?: boolean;
  user?: any;
  roles?: string[];
}) => {
  const { isLoading = false, isAuthenticated = false, user = null, roles = [] } = overrides;

  return {
    isLoading,
    isAuthenticated,
    user,
    hasRole: (role: string) => roles.some(r => r.toLowerCase() === role.toLowerCase()),
    getPrimaryRole: () => {
      if (roles.includes(ROLES.ADMIN)) return ROLES.ADMIN;
      if (roles.includes(ROLES.INSTRUCTOR)) return ROLES.INSTRUCTOR;
      if (roles.includes(ROLES.MENTOR)) return ROLES.MENTOR;
      if (roles.includes(ROLES.TRAINEE)) return ROLES.TRAINEE;
      return roles[0]?.toLowerCase() ?? null;
    },
    error: null,
  };
};

jest.mock("@/stores", () => ({
  useAuthStore: jest.fn(),
}));

import { useAuthStore } from "@/stores";

const mockUseAuthStore = useAuthStore as jest.Mock;

describe("ProtectedRoute", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it("should show loading spinner when auth is loading", () => {
    mockUseAuthStore.mockReturnValue(createMockStore({ isLoading: true }));

    render(
      <ProtectedRoute allowedRoles={[ROLES.TRAINEE]}>
        <div>Protected Content</div>
      </ProtectedRoute>
    );

    expect(screen.queryByText("Protected Content")).not.toBeInTheDocument();
  });

  it("should redirect to login when not authenticated", () => {
    mockUseAuthStore.mockReturnValue(createMockStore({ isLoading: false, isAuthenticated: false }));

    render(
      <ProtectedRoute allowedRoles={[ROLES.TRAINEE]}>
        <div>Protected Content</div>
      </ProtectedRoute>
    );

    expect(mockReplace).toHaveBeenCalledWith("/login");
    expect(screen.queryByText("Protected Content")).not.toBeInTheDocument();
  });

  it("should render children when user has allowed role", () => {
    mockUseAuthStore.mockReturnValue(
      createMockStore({
        isLoading: false,
        isAuthenticated: true,
        user: { id: 1 },
        roles: [ROLES.TRAINEE],
      })
    );

    render(
      <ProtectedRoute allowedRoles={[ROLES.TRAINEE]}>
        <div>Protected Content</div>
      </ProtectedRoute>
    );

    expect(screen.getByText("Protected Content")).toBeInTheDocument();
    expect(mockReplace).not.toHaveBeenCalled();
  });

  it("should redirect to trainee dashboard when trainee tries to access admin route", () => {
    mockUseAuthStore.mockReturnValue(
      createMockStore({
        isLoading: false,
        isAuthenticated: true,
        user: { id: 1 },
        roles: [ROLES.TRAINEE],
      })
    );

    render(
      <ProtectedRoute allowedRoles={[ROLES.ADMIN]}>
        <div>Admin Only Content</div>
      </ProtectedRoute>
    );

    expect(mockReplace).toHaveBeenCalledWith("/trainee");
    expect(screen.queryByText("Admin Only Content")).not.toBeInTheDocument();
  });

  it("should allow admin access to any protected route", () => {
    mockUseAuthStore.mockReturnValue(
      createMockStore({
        isLoading: false,
        isAuthenticated: true,
        user: { id: 1 },
        roles: [ROLES.ADMIN],
      })
    );

    render(
      <ProtectedRoute allowedRoles={[ROLES.ADMIN, ROLES.TRAINEE]}>
        <div>Mixed Access Content</div>
      </ProtectedRoute>
    );

    expect(screen.getByText("Mixed Access Content")).toBeInTheDocument();
    expect(mockReplace).not.toHaveBeenCalled();
  });

  it("should handle multiple allowed roles", () => {
    mockUseAuthStore.mockReturnValue(
      createMockStore({
        isLoading: false,
        isAuthenticated: true,
        user: { id: 1 },
        roles: [ROLES.MENTOR],
      })
    );

    render(
      <ProtectedRoute allowedRoles={[ROLES.MENTOR, ROLES.INSTRUCTOR, ROLES.ADMIN]}>
        <div>Mentor Content</div>
      </ProtectedRoute>
    );

    expect(screen.getByText("Mentor Content")).toBeInTheDocument();
    expect(mockReplace).not.toHaveBeenCalled();
  });

  it("should redirect instructor to mentor dashboard when accessing admin-only route", () => {
    mockUseAuthStore.mockReturnValue(
      createMockStore({
        isLoading: false,
        isAuthenticated: true,
        user: { id: 1 },
        roles: [ROLES.INSTRUCTOR],
      })
    );

    render(
      <ProtectedRoute allowedRoles={[ROLES.ADMIN]}>
        <div>Admin Only</div>
      </ProtectedRoute>
    );

    expect(mockReplace).toHaveBeenCalledWith("/mentor");
    expect(screen.queryByText("Admin Only")).not.toBeInTheDocument();
  });

  it("should render children when no specific roles required", () => {
    mockUseAuthStore.mockReturnValue(
      createMockStore({
        isLoading: false,
        isAuthenticated: true,
        user: { id: 1 },
        roles: [ROLES.TRAINEE],
      })
    );

    render(
      <ProtectedRoute>
        <div>Any Authenticated User</div>
      </ProtectedRoute>
    );

    expect(screen.getByText("Any Authenticated User")).toBeInTheDocument();
    expect(mockReplace).not.toHaveBeenCalled();
  });
});
