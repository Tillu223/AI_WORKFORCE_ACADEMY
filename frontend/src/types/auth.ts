export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  username: string;
  password: string;
  full_name: string;
  tenant_id: number;
  department?: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token?: string;
  token_type: string;
}

export interface RefreshTokenRequest {
  refresh_token: string;
}

export interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
}

export interface User {
  id: number;
  email: string;
  username: string;
  full_name: string;
  department?: string;
  is_active: boolean;
  is_verified: boolean;
  tenant_id: number;
  roles: Role[];
  created_at: string;
  updated_at: string;
  last_login?: string;
}

export interface Role {
  id: number;
  name: string;
  description?: string;
}
