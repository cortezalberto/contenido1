import { useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'
import { useAuthStore } from '@/stores/authStore'
import { authService } from '@/services/authService'
import type { LoginRequest, RegisterRequest } from '@/types'

/**
 * Authentication Hook
 *
 * SECURITY: Uses httpOnly cookies for refresh tokens
 * - Session restoration is handled by AuthInitializer component
 * - Access token stored in memory only (authStore)
 * - Refresh token stored in httpOnly cookie (handled by backend)
 *
 * NOTE: This hook no longer handles session restoration on mount.
 * That responsibility has been moved to AuthInitializer to prevent
 * multiple restoration attempts causing infinite loops.
 */
export function useAuth() {
  const navigate = useNavigate()
  const {
    user,
    accessToken,
    isAuthenticated,
    isLoading,
    login: storeLogin,
    logout: storeLogout,
  } = useAuthStore()

  const login = useCallback(
    async (data: LoginRequest) => {
      try {
        const response = await authService.login(data)
        // Refresh token is set as httpOnly cookie by backend
        storeLogin(response.user, response.access_token)
        toast.success('Inicio de sesión exitoso')
        navigate('/dashboard')
        return response
      } catch (error: unknown) {
        const message =
          error instanceof Error ? error.message : 'Error al iniciar sesión'
        toast.error(message)
        throw error
      }
    },
    [storeLogin, navigate]
  )

  const register = useCallback(async (data: RegisterRequest) => {
    try {
      const response = await authService.register(data)
      toast.success('Registro exitoso. Revisa tu correo para verificar tu cuenta.')
      return response
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Error al registrarse'
      toast.error(message)
      throw error
    }
  }, [])

  const logout = useCallback(async () => {
    try {
      // Pass current access token to blacklist it
      await authService.logout(accessToken || undefined)
    } catch {
      // Ignore logout errors - cookie will be cleared by backend
    } finally {
      storeLogout()
      toast.success('Sesión cerrada')
      navigate('/login')
    }
  }, [accessToken, storeLogout, navigate])

  const hasRole = useCallback(
    (roles: string | string[]) => {
      if (!user) return false
      const roleArray = Array.isArray(roles) ? roles : [roles]
      return roleArray.includes(user.role)
    },
    [user]
  )

  return {
    user,
    isAuthenticated,
    isLoading,
    login,
    register,
    logout,
    hasRole,
  }
}