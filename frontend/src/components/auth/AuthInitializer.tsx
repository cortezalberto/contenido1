import { ReactNode, useEffect, useRef, useState } from 'react'
import { Loader2 } from 'lucide-react'
import { useAuthStore } from '@/stores/authStore'
import { authService } from '@/services/authService'

interface AuthInitializerProps {
  children: ReactNode
}

/**
 * AuthInitializer Component
 *
 * This component handles the initial authentication check on app load.
 * It tries to restore the session from the httpOnly refresh token cookie.
 *
 * This should wrap the entire app to ensure auth state is initialized
 * before any routes are rendered.
 */
export function AuthInitializer({ children }: AuthInitializerProps) {
  const [isInitializing, setIsInitializing] = useState(true)
  const initRef = useRef(false)

  useEffect(() => {
    // Prevent double init in strict mode
    if (initRef.current) return
    initRef.current = true

    const initAuth = async () => {
      const { user, accessToken, login, setLoading } = useAuthStore.getState()

      // If we already have user data, just mark as not loading
      if (user && accessToken) {
        setLoading(false)
        setIsInitializing(false)
        return
      }

      // Try to restore session from httpOnly cookie
      try {
        const session = await authService.tryRestoreSession()
        if (session) {
          login(session.user, session.accessToken)
        } else {
          // No session - just set loading to false without triggering logout
          setLoading(false)
        }
      } catch {
        // Error restoring session - just set loading to false
        setLoading(false)
      }

      setIsInitializing(false)
    }

    initAuth()
  }, [])

  // Show loading spinner while checking auth
  if (isInitializing) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <Loader2 className="h-8 w-8 animate-spin text-primary-600 mx-auto" />
          <p className="mt-2 text-sm text-gray-500">Cargando...</p>
        </div>
      </div>
    )
  }

  return <>{children}</>
}