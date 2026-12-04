import api from "@/lib/api";
import { TOKEN_KEYS } from "@/lib/constants";
import type { LoginRequest, RegisterRequest, TokenResponse, User } from "@/types";

function setAuthCookie(user: User): void {
  const primaryRole = user.roles?.find(r => r.name === "admin")?.name
    || user.roles?.find(r => r.name === "mentor")?.name
    || user.roles?.find(r => r.name === "trainee")?.name
    || user.roles?.[0]?.name
    || "trainee";

  const maxAge = 60 * 60 * 24 * 7; // 7 days
  document.cookie = `auth_role=${primaryRole}; path=/; max-age=${maxAge}; SameSite=Lax`;
  document.cookie = `auth_active=1; path=/; max-age=${maxAge}; SameSite=Lax`;
}

function clearAuthCookie(): void {
  document.cookie = "auth_role=; path=/; max-age=0";
  document.cookie = "auth_active=; path=/; max-age=0";
}

export const authService = {
  async login(credentials: LoginRequest): Promise<TokenResponse> {
    const response = await api.post<TokenResponse>("/auth/login", credentials);
    const { access_token, refresh_token } = response.data;

    localStorage.setItem(TOKEN_KEYS.ACCESS_TOKEN, access_token);
    if (refresh_token) {
      localStorage.setItem(TOKEN_KEYS.REFRESH_TOKEN, refresh_token);
    }

    // Fetch user to set role cookie for middleware
    try {
      const user = await api.get<User>("/users/me");
      setAuthCookie(user.data);
    } catch {
      // Cookie will be set on next getCurrentUser call
    }

    return response.data;
  },

  async register(data: RegisterRequest): Promise<{ message: string; user: Partial<User> }> {
    const response = await api.post("/auth/register", data);
    return response.data;
  },

  async logout(): Promise<void> {
    try {
      await api.post("/auth/logout");
    } finally {
      localStorage.removeItem(TOKEN_KEYS.ACCESS_TOKEN);
      localStorage.removeItem(TOKEN_KEYS.REFRESH_TOKEN);
      clearAuthCookie();
    }
  },

  async refreshToken(refreshToken: string): Promise<TokenResponse> {
    const response = await api.post<TokenResponse>("/auth/refresh", {
      refresh_token: refreshToken,
    });
    return response.data;
  },

  getAccessToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem(TOKEN_KEYS.ACCESS_TOKEN);
  },

  isAuthenticated(): boolean {
    return !!this.getAccessToken();
  },

  async getCurrentUser(): Promise<User> {
    const response = await api.get<User>("/users/me");
    setAuthCookie(response.data);
    return response.data;
  },
};
