import api from "@/lib/api";
import { TOKEN_KEYS } from "@/lib/constants";
import type { LoginRequest, RegisterRequest, TokenResponse, User } from "@/types";

export const authService = {
  async login(credentials: LoginRequest): Promise<TokenResponse> {
    const response = await api.post<TokenResponse>("/auth/login", credentials);
    const { access_token, refresh_token } = response.data;

    localStorage.setItem(TOKEN_KEYS.ACCESS_TOKEN, access_token);
    if (refresh_token) {
      localStorage.setItem(TOKEN_KEYS.REFRESH_TOKEN, refresh_token);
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
    return response.data;
  },
};
