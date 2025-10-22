import api from "./api";
import { User, LoginCredentials, RegisterCredentials } from "../types";

export interface AuthResponse {
  access_token: string;
  refresh_token: string;
  user: User;
  needs_onboarding?: boolean;
}

class AuthService {
  private readonly TOKEN_KEY = "authToken";
  private readonly REFRESH_TOKEN_KEY = "refreshToken";
  private readonly USER_KEY = "userData";
  private readonly ONBOARDING_KEY = "needsOnboarding";

  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    try {
      const response = await api.post("/auth/login", credentials);
      const authData = response.data;

      // Store tokens and user data
      this.setAuthData(authData);

      // Clear chat and conversation storage for new login
      const ChatStorageService = (await import("./chatStorageService")).default;
      ChatStorageService.clearMessages();
      localStorage.removeItem("aura_conversations");
      localStorage.removeItem("aura_active_conversation_id");

      return authData;
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || "Login failed");
    }
  }

  async register(credentials: RegisterCredentials): Promise<AuthResponse> {
    try {
      // Convert name to full_name for backend
      const backendCredentials = {
        full_name: credentials.name || credentials.full_name,
        email: credentials.email,
        password: credentials.password,
      };

      const response = await api.post("/auth/register", backendCredentials);
      const authData = response.data;

      // Store tokens and user data
      this.setAuthData(authData);

      return authData;
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || "Registration failed");
    }
  }

  async logout(): Promise<void> {
    try {
      const refreshToken = this.getRefreshToken();
      if (refreshToken) {
        await api.post("/auth/logout", { refresh_token: refreshToken });
      }
    } catch (error) {
      // Even if logout fails on server, we still clear local data
      console.error("Logout error:", error);
    } finally {
      this.clearAuthData();
    }
  }

  async refreshToken(): Promise<string | null> {
    try {
      const refreshToken = this.getRefreshToken();
      if (!refreshToken) {
        throw new Error("No refresh token available");
      }

      const response = await api.post("/auth/refresh", {
        refresh_token: refreshToken,
      });

      const { access_token, refresh_token: newRefreshToken } = response.data;

      // Update stored tokens
      localStorage.setItem(this.TOKEN_KEY, access_token);
      if (newRefreshToken) {
        localStorage.setItem(this.REFRESH_TOKEN_KEY, newRefreshToken);
      }

      return access_token;
    } catch (error) {
      this.clearAuthData();
      throw error;
    }
  }

  async getCurrentUser(): Promise<User> {
    try {
      const response = await api.get("/auth/me");
      const user = response.data;

      // Update stored user data
      localStorage.setItem(this.USER_KEY, JSON.stringify(user));

      return user;
    } catch (error: any) {
      throw new Error(
        error.response?.data?.detail || "Failed to get user data"
      );
    }
  }

  async updateProfile(data: Partial<User>): Promise<User> {
    try {
      const response = await api.put("/auth/profile", data);
      const user = response.data;

      // Update stored user data
      localStorage.setItem(this.USER_KEY, JSON.stringify(user));

      return user;
    } catch (error: any) {
      throw new Error(
        error.response?.data?.detail || "Failed to update profile"
      );
    }
  }

  async changePassword(
    currentPassword: string,
    newPassword: string
  ): Promise<void> {
    try {
      await api.put("/auth/change-password", {
        current_password: currentPassword,
        new_password: newPassword,
      });
    } catch (error: any) {
      throw new Error(
        error.response?.data?.detail || "Failed to change password"
      );
    }
  }

  // Token management methods
  getToken(): string | null {
    return localStorage.getItem(this.TOKEN_KEY);
  }

  getRefreshToken(): string | null {
    return localStorage.getItem(this.REFRESH_TOKEN_KEY);
  }

  getUserData(): User | null {
    try {
      const userData = localStorage.getItem(this.USER_KEY);
      return userData ? JSON.parse(userData) : null;
    } catch {
      return null;
    }
  }

  isAuthenticated(): boolean {
    const token = this.getToken();
    const userData = this.getUserData();
    return !!(token && userData);
  }

  private setAuthData(authData: AuthResponse): void {
    localStorage.setItem(this.TOKEN_KEY, authData.access_token);
    localStorage.setItem(this.REFRESH_TOKEN_KEY, authData.refresh_token);
    localStorage.setItem(this.USER_KEY, JSON.stringify(authData.user));

    // Store onboarding status
    if (authData.needs_onboarding !== undefined) {
      localStorage.setItem(
        this.ONBOARDING_KEY,
        authData.needs_onboarding.toString()
      );
    }
  }

  private clearAuthData(): void {
    localStorage.removeItem(this.TOKEN_KEY);
    localStorage.removeItem(this.REFRESH_TOKEN_KEY);
    localStorage.removeItem(this.USER_KEY);
    localStorage.removeItem(this.ONBOARDING_KEY);
  }

  // Check if token is expired (simple check based on JWT structure)
  isTokenExpired(token?: string): boolean {
    try {
      const tokenToCheck = token || this.getToken();
      if (!tokenToCheck) return true;

      // If token looks like a JWT (has three dot-separated parts), try to decode exp
      const parts = tokenToCheck.split(".");
      if (parts.length === 3) {
        const payload = JSON.parse(atob(parts[1]));
        const currentTime = Math.floor(Date.now() / 1000);
        return payload.exp < currentTime;
      }

      // For opaque/non-JWT tokens, we cannot determine expiry client-side
      // Assume not expired and rely on server 401s/refresh flow
      return false;
    } catch {
      // On decode failure, treat as opaque token (not expired client-side)
      return false;
    }
  }

  // Onboarding methods
  needsOnboarding(): boolean {
    const needsOnboarding = localStorage.getItem(this.ONBOARDING_KEY);
    return needsOnboarding === "true";
  }

  setOnboardingCompleted(): void {
    localStorage.setItem(this.ONBOARDING_KEY, "false");
  }

  async refreshOnboardingStatus(): Promise<boolean> {
    try {
      const response = await api.get("/user-profile/profile");
      if (response.data && response.data.onboarding_completed !== undefined) {
        const completed = response.data.onboarding_completed;
        localStorage.setItem(this.ONBOARDING_KEY, (!completed).toString());
        return !completed; // Return true if needs onboarding
      }
      return this.needsOnboarding(); // Fallback to local storage
    } catch (error) {
      console.error("Failed to refresh onboarding status:", error);
      return this.needsOnboarding(); // Fallback to local storage
    }
  }
}

export const authService = new AuthService();
export default authService;
