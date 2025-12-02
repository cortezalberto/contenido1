/**
 * Error Boundary Component
 * Catches JavaScript errors in child components and displays fallback UI
 */

import React from 'react'
import { useQueryErrorResetBoundary } from '@tanstack/react-query'
import { AlertTriangle, RefreshCw, Home } from 'lucide-react'
import { Button } from '@/components/ui'
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui'

// ============================================================================
// Types
// ============================================================================

interface ErrorBoundaryProps {
  children: React.ReactNode
  /** Custom fallback component */
  fallback?: React.ReactNode
  /** Callback when error occurs */
  onError?: (error: Error, errorInfo: React.ErrorInfo) => void
  /** Show detailed error in development */
  showDetails?: boolean
}

interface ErrorBoundaryState {
  hasError: boolean
  error: Error | null
  errorInfo: React.ErrorInfo | null
}

// ============================================================================
// Class Component (required for error boundaries)
// ============================================================================

class ErrorBoundaryClass extends React.Component<
  ErrorBoundaryProps & { onReset?: () => void },
  ErrorBoundaryState
> {
  constructor(props: ErrorBoundaryProps & { onReset?: () => void }) {
    super(props)
    this.state = {
      hasError: false,
      error: null,
      errorInfo: null,
    }
  }

  static getDerivedStateFromError(error: Error): Partial<ErrorBoundaryState> {
    return { hasError: true, error }
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    this.setState({ errorInfo })

    // Log error
    console.error('[ErrorBoundary] Caught error:', error)
    console.error('[ErrorBoundary] Component stack:', errorInfo.componentStack)

    // Call optional error handler
    this.props.onError?.(error, errorInfo)
  }

  handleReset = () => {
    this.setState({
      hasError: false,
      error: null,
      errorInfo: null,
    })
    this.props.onReset?.()
  }

  handleGoHome = () => {
    window.location.href = '/'
  }

  render() {
    if (this.state.hasError) {
      // Custom fallback provided
      if (this.props.fallback) {
        return this.props.fallback
      }

      const isDev = import.meta.env.DEV
      const showDetails = this.props.showDetails ?? isDev

      return (
        <div className="min-h-[400px] flex items-center justify-center p-4">
          <Card className="max-w-lg w-full">
            <CardHeader className="text-center">
              <div className="mx-auto w-12 h-12 rounded-full bg-red-100 flex items-center justify-center mb-4">
                <AlertTriangle className="h-6 w-6 text-red-600" />
              </div>
              <CardTitle className="text-xl">Algo salio mal</CardTitle>
            </CardHeader>
            <CardContent className="text-center">
              <p className="text-muted-foreground mb-4">
                Ha ocurrido un error inesperado. Por favor, intenta recargar la pagina
                o vuelve al inicio.
              </p>

              {showDetails && this.state.error && (
                <details className="text-left mt-4 p-3 bg-muted rounded-md">
                  <summary className="cursor-pointer text-sm font-medium mb-2">
                    Detalles del error (desarrollo)
                  </summary>
                  <pre className="text-xs overflow-auto max-h-40 text-red-600">
                    {this.state.error.toString()}
                    {this.state.errorInfo?.componentStack}
                  </pre>
                </details>
              )}
            </CardContent>
            <CardFooter className="flex justify-center gap-3">
              <Button variant="outline" onClick={this.handleReset}>
                <RefreshCw className="h-4 w-4 mr-2" />
                Reintentar
              </Button>
              <Button onClick={this.handleGoHome}>
                <Home className="h-4 w-4 mr-2" />
                Ir al inicio
              </Button>
            </CardFooter>
          </Card>
        </div>
      )
    }

    return this.props.children
  }
}

// ============================================================================
// Functional Wrapper (integrates with React Query)
// ============================================================================

/**
 * Error Boundary with React Query integration
 * Automatically resets queries when boundary resets
 */
export function ErrorBoundary(props: ErrorBoundaryProps) {
  const { reset } = useQueryErrorResetBoundary()

  return <ErrorBoundaryClass {...props} onReset={reset} />
}

// ============================================================================
// Specialized Error Boundaries
// ============================================================================

/**
 * Page-level error boundary with full-page fallback
 */
export function PageErrorBoundary({ children }: { children: React.ReactNode }) {
  const { reset } = useQueryErrorResetBoundary()

  return (
    <ErrorBoundaryClass
      onReset={reset}
      fallback={
        <div className="min-h-screen flex items-center justify-center bg-background">
          <Card className="max-w-lg w-full mx-4">
            <CardHeader className="text-center">
              <div className="mx-auto w-16 h-16 rounded-full bg-red-100 flex items-center justify-center mb-4">
                <AlertTriangle className="h-8 w-8 text-red-600" />
              </div>
              <CardTitle className="text-2xl">Error de pagina</CardTitle>
            </CardHeader>
            <CardContent className="text-center">
              <p className="text-muted-foreground">
                No se pudo cargar esta pagina. Por favor, recarga o vuelve al inicio.
              </p>
            </CardContent>
            <CardFooter className="flex justify-center gap-3">
              <Button variant="outline" onClick={() => window.location.reload()}>
                <RefreshCw className="h-4 w-4 mr-2" />
                Recargar
              </Button>
              <Button onClick={() => (window.location.href = '/')}>
                <Home className="h-4 w-4 mr-2" />
                Ir al inicio
              </Button>
            </CardFooter>
          </Card>
        </div>
      }
    >
      {children}
    </ErrorBoundaryClass>
  )
}

/**
 * Component-level error boundary with inline fallback
 */
export function ComponentErrorBoundary({
  children,
  name = 'componente',
}: {
  children: React.ReactNode
  name?: string
}) {
  const { reset } = useQueryErrorResetBoundary()

  return (
    <ErrorBoundaryClass
      onReset={reset}
      fallback={
        <div className="p-4 border border-red-200 rounded-lg bg-red-50">
          <div className="flex items-center gap-2 text-red-700 mb-2">
            <AlertTriangle className="h-4 w-4" />
            <span className="font-medium">Error en {name}</span>
          </div>
          <p className="text-sm text-red-600 mb-3">
            No se pudo cargar este {name}.
          </p>
          <Button
            size="sm"
            variant="outline"
            onClick={() => window.location.reload()}
            className="border-red-300 text-red-700 hover:bg-red-100"
          >
            <RefreshCw className="h-3 w-3 mr-1" />
            Reintentar
          </Button>
        </div>
      }
    >
      {children}
    </ErrorBoundaryClass>
  )
}

export default ErrorBoundary
