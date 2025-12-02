import axios from 'axios'
import api, { API_BASE_URL, refreshAccessToken } from './api'
import type { LoginRequest, RegisterRequest, User, MessageResponse } from '@/types'

// Note: axios is still used for getCurrentUserRaw which needs custom headers

/**
 * Auth Response - Updated for cookie-based auth
 * Refresh token is now stored in httpOnly cookie, not in response body
 */
export interface AuthResponseWithCookie {
  access_token: string
  token_type: string
  expires_in: number
  user: User
}

/**
 * Refresh Response - Only access token in body
 */
export interface RefreshResponse {
  access_token: string
  token_type: string
  expires_in: number
}

export const authService = {
  /**
   * Login user
   * Access token returned in body, refresh token set as httpOnly cookie by backend
   */
  async login(data: LoginRequest): Promise<AuthResponseWithCookie> {
    const response = await api.post<AuthResponseWithCookie>('/auth/login', data)
    return response.data
  },

  async register(data: RegisterRequest): Promise<MessageResponse> {
    const response = await api.post<MessageResponse>('/auth/register', data)
    return response.data
  },

  /**
   * Logout user
   * Refresh token is automatically sent via httpOnly cookie
   * Access token can optionally be sent to blacklist it
   */
  async logout(accessToken?: string): Promise<void> {
    await api.post('/auth/logout', {
      access_token: accessToken,
    })
  },

  /**
   * Refresh access token using raw axios (no interceptors)
   * This prevents infinite loops when the refresh token is invalid
   * Uses centralized function from api.ts to avoid duplication
   */
  async refreshTokenRaw(): Promise<RefreshResponse> {
    const result = await refreshAccessToken()
    if (!result) {
      throw new Error('Token refresh failed')
    }
    return result
  },

  /**
   * Refresh access token
   * Refresh token is automatically sent via httpOnly cookie
   */
  async refreshToken(): Promise<RefreshResponse> {
    const response = await api.post<RefreshResponse>('/auth/refresh', {})
    return response.data
  },

  /**
   * Get current user using raw axios with provided token
   */
  async getCurrentUserRaw(accessToken: string): Promise<User> {
    const response = await axios.get<User>(`${API_BASE_URL}/auth/me`, {
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${accessToken}`,
      },
      withCredentials: true,
      timeout: 10000,
    })
    return response.data
  },

  async getCurrentUser(): Promise<User> {
    const response = await api.get<User>('/auth/me')
    return response.data
  },

  async verifyEmail(userId: string, token: string): Promise<MessageResponse> {
    const response = await api.post<MessageResponse>(`/auth/verify-email/${userId}`, {
      token,
    })
    return response.data
  },

  async requestPasswordReset(email: string): Promise<MessageResponse> {
    const response = await api.post<MessageResponse>('/auth/forgot-password', {
      email,
    })
    return response.data
  },

  async resetPassword(token: string, newPassword: string, confirmPassword: string): Promise<MessageResponse> {
    const response = await api.post<MessageResponse>('/auth/reset-password', {
      token,
      new_password: newPassword,
      confirm_password: confirmPassword,
    })
    return response.data
  },

  /**
   * Try to restore session on app init
   * Uses raw axios to avoid interceptor loops when there's no valid session
   */
  async tryRestoreSession(): Promise<{ user: User; accessToken: string } | null> {
    try {
      // Try to refresh token using raw axios (no interceptors)
      const tokens = await this.refreshTokenRaw()
      // Get user info with new access token
      const user = await this.getCurrentUserRaw(tokens.access_token)
      return { user, accessToken: tokens.access_token }
    } catch {
      // No valid session - this is expected for unauthenticated users
      return null
    }
  },
}