/**
 * API Client Configuration
 * Centralized axios instance with interceptors for auth handling
 *
 * SECURITY: Uses httpOnly cookies for refresh tokens.
 * - Access token is stored in memory (authStore)
 * - Refresh token is stored in httpOnly cookie (handled by backend)
 * - withCredentials=true enables cookie sending
 */

import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'
import { useAuthStore } from '@/stores/authStore'

// ============================================================================
// Constants
// ============================================================================

export const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1'

// ============================================================================
// Axios Instance
// ============================================================================

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 seconds timeout
  withCredentials: true, // IMPORTANT: Send cookies with requests
})

// ============================================================================
// Token Refresh Logic
// ============================================================================

/**
 * Refresh access token using refresh token from httpOnly cookie
 * Uses raw axios to avoid interceptor loops
 * The refresh token is automatically sent via httpOnly cookie
 *
 * NOTE: This function is also used by authService.refreshTokenRaw()
 */
export async function refreshAccessToken(): Promise<{
  access_token: string
  token_type: string
  expires_in: number
} | null> {
  try {
    const response = await axios.post(
      `${API_BASE_URL}/auth/refresh`,
      {}, // Empty body - refresh token comes from cookie
      {
        headers: { 'Content-Type': 'application/json' },
        timeout: 10000,
        withCredentials: true, // Send the httpOnly cookie
      }
    )
    return response.data
  } catch {
    // Don't log error details to avoid exposing info
    console.warn('[API] Token refresh failed')
    return null
  }
}

// ============================================================================
// Request Interceptor
// ============================================================================

api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = useAuthStore.getState().accessToken
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    console.error('[API] Request interceptor error:', error)
    return Promise.reject(error)
  }
)

// ============================================================================
// Response Interceptor
// ============================================================================

// Track if we're currently refreshing to prevent multiple refresh attempts
let isRefreshing = false
let refreshSubscribers: ((token: string) => void)[] = []

/**
 * Subscribe to token refresh completion
 */
function subscribeTokenRefresh(callback: (token: string) => void) {
  refreshSubscribers.push(callback)
}

/**
 * Notify all subscribers that token has been refreshed
 */
function onTokenRefreshed(newToken: string) {
  refreshSubscribers.forEach((callback) => callback(newToken))
  refreshSubscribers = []
}

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & {
      _retry?: boolean
    }

    // Only handle 401 errors that haven't been retried
    if (error.response?.status !== 401 || originalRequest._retry) {
      return Promise.reject(error)
    }

    const authStore = useAuthStore.getState()

    // If we're already refreshing, queue this request
    if (isRefreshing) {
      return new Promise((resolve) => {
        subscribeTokenRefresh((newToken: string) => {
          originalRequest.headers.Authorization = `Bearer ${newToken}`
          resolve(api(originalRequest))
        })
      })
    }

    // Mark request as retry and start refresh
    originalRequest._retry = true
    isRefreshing = true

    try {
      // Refresh token is sent automatically via httpOnly cookie
      const tokens = await refreshAccessToken()

      if (!tokens) {
        throw new Error('Token refresh returned null')
      }

      // Update store with new access token only (refresh token is in cookie)
      authStore.setAccessToken(tokens.access_token)

      // Notify waiting requests
      onTokenRefreshed(tokens.access_token)

      // Retry original request with new token
      originalRequest.headers.Authorization = `Bearer ${tokens.access_token}`
      return api(originalRequest)
    } catch (refreshError) {
      // Refresh failed, logout and redirect
      console.warn('[API] Token refresh failed, logging out')
      authStore.logout()
      window.location.href = '/login'
      return Promise.reject(refreshError)
    } finally {
      isRefreshing = false
    }
  }
)

// ============================================================================
// Helper Functions
// ============================================================================

/**
 * Check if an error is a network error
 */
export function isNetworkError(error: unknown): boolean {
  return error instanceof AxiosError && !error.response && error.code === 'ERR_NETWORK'
}

/**
 * Check if an error is an authentication error
 */
export function isAuthError(error: unknown): boolean {
  return error instanceof AxiosError && error.response?.status === 401
}

/**
 * Get the API base URL
 */
export function getApiBaseUrl(): string {
  return API_BASE_URL
}

export default api
