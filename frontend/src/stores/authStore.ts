import { create } from "zustand";
import { authService } from "@/services/authService";
import type { LoginRequest, AuthState } from "@/types";
import { TOKEN_KEYS, ROLES } from "@/lib/constants";

interface AuthStore extends AuthState {
  login: (credentials: LoginRequest) => Promise<void>;
  logout: () => Promise<void>;
  restoreSession: () => Promise<void>;
  hasRole: (role: string) => boolean;
  getPrimaryRole: () => string | null;
}

export const useAuthStore = create<AuthStore>((set, get) => ({
  user: null,
  isAuthenticated: false,
  isLoading: true,
  error: null,

  login: async (credentials: LoginRequest) => {
    set({ isLoading: true, error: null });
    try {
      await authService.login(credentials);
      const user = await authService.getCurrentUser();
      set({ user, isAuthenticated: true, isLoading: false });
    } catch (error) {
      const message = error instanceof Error ? error.message : "Login failed";
      set({ error: message, isLoading: false });
      throw error;
    }
  },

  logout: async () => {
    set({ isLoading: true });
    try {
      await authService.logout();
    } finally {
      set({ user: null, isAuthenticated: false, isLoading: false, error: null });
    }
  },

  restoreSession: async () => {
    if (typeof window === "undefined") {
      set({ isLoading: false });
      return;
    }

    const token = localStorage.getItem(TOKEN_KEYS.ACCESS_TOKEN);
    if (!token) {
      set({ isLoading: false, isAuthenticated: false });
      return;
    }

    try {
      const user = await authService.getCurrentUser();
      set({ user, isAuthenticated: true, isLoading: false });
    } catch {
      localStorage.removeItem(TOKEN_KEYS.ACCESS_TOKEN);
      localStorage.removeItem(TOKEN_KEYS.REFRESH_TOKEN);
      set({ user: null, isAuthenticated: false, isLoading: false });
    }
  },

  hasRole: (role: string) => {
    const { user } = get();
    return user?.roles?.some((r) => r.name.toLowerCase() === role.toLowerCase()) ?? false;
  },

  getPrimaryRole: () => {
    const { user, hasRole } = get();
    if (!user) return null;

    // Priority: admin > mentor > trainee
    if (hasRole(ROLES.ADMIN)) return ROLES.ADMIN;
    if (hasRole(ROLES.INSTRUCTOR)) return ROLES.INSTRUCTOR;
    if (hasRole(ROLES.MENTOR)) return ROLES.MENTOR;
    if (hasRole(ROLES.TRAINEE)) return ROLES.TRAINEE;

    // Fallback to first role
    return user.roles?.[0]?.name.toLowerCase() ?? null;
  },
}));
