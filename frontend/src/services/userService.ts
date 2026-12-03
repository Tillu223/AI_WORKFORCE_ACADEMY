import api from "@/lib/api";
import type { User, ProfileUpdate, PasswordChangeRequest } from "@/types";

export const userService = {
  async getUser(userId: number): Promise<User> {
    const response = await api.get<User>(`/users/${userId}`);
    return response.data;
  },

  async getUsers(tenantId: number, skip = 0, limit = 100): Promise<User[]> {
    const response = await api.get<User[]>("/users", {
      params: { tenant_id: tenantId, skip, limit },
    });
    return response.data;
  },

  async updateUser(userId: number, data: Partial<User>): Promise<User> {
    const response = await api.put<User>(`/users/${userId}`, data);
    return response.data;
  },

  async deleteUser(userId: number): Promise<void> {
    await api.delete(`/users/${userId}`);
  },

  async getCurrentUserProfile(): Promise<User> {
    const response = await api.get<User>("/users/me");
    return response.data;
  },

  async updateProfile(userId: number, data: ProfileUpdate): Promise<User> {
    const response = await api.put<User>(`/users/${userId}`, data);
    return response.data;
  },

  async changePassword(_data: PasswordChangeRequest): Promise<{ message: string }> {
    throw new Error("Password change API not implemented. See docs/MISSING_APIS_PHASE_7_6.md");
  },
};
