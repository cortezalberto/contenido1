import { create } from 'zustand'
import type { User } from '@/types'

/**
 * Auth Store
 *
 * SECURITY NOTE: This store no longer persists tokens to localStorage.
 * - Access token is stored in memory only (cleared on page refresh)
 * - Refresh token is stored in httpOnly cookie by the backend (not accessible via JS)
 *
 * This prevents XSS attacks from stealing tokens. The tradeoff is that users
 * need to re-authenticate after closing the browser, but the refresh token
 * cookie will auto-refresh the access token on page load.
 */

interface AuthState {
  user: User | null
  accessToken: string | null
  isAuthenticated: boolean
  isLoading: boolean

  // Actions
  setUser: (user: User) => void
  setAccessToken: (accessToken: string) => void
  login: (user: User, accessToken: string) => void
  logout: () => void
  setLoading: (loading: boolean) => void
}

export const useAuthStore = create<AuthState>()((set) => ({
  user: null,
  accessToken: null,
  isAuthenticated: false,
  isLoading: true, // Start with loading=true to check for existing session

  setUser: (user) =>
    set({
      user,
      isAuthenticated: true,
    }),

  setAccessToken: (accessToken) =>
    set({
      accessToken,
    }),

  login: (user, accessToken) =>
    set({
      user,
      accessToken,
      isAuthenticated: true,
      isLoading: false,
    }),

  logout: () =>
    set({
      user: null,
      accessToken: null,
      isAuthenticated: false,
      isLoading: false,
    }),

  setLoading: (loading) =>
    set({
      isLoading: loading,
    }),
}))
