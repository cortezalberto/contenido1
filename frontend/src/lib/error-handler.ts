/**
 * Centralized Error Handler Utility
 * Provides consistent error handling across the application
 */

import { AxiosError } from 'axios'
import { toast } from 'sonner'

// API Error Response structure from backend
interface ApiErrorResponse {
  detail: string | { msg: string; type: string }[]
}

// Standardized error structure
export interface AppError {
  message: string
  code?: string
  status?: number
  field?: string
  details?: string[]
}

/**
 * Extract error message from various error types
 */
export function extractErrorMessage(error: unknown): string {
  // Handle Axios errors
  if (error instanceof AxiosError) {
    const response = error.response?.data as ApiErrorResponse | undefined

    // Handle validation errors (array of details)
    if (response?.detail && Array.isArray(response.detail)) {
      return response.detail.map((d) => d.msg).join(', ')
    }

    // Handle string detail message
    if (response?.detail && typeof response.detail === 'string') {
      return response.detail
    }

    // Handle HTTP status-based messages
    switch (error.response?.status) {
      case 400:
        return 'Solicitud invalida. Verifica los datos ingresados.'
      case 401:
        return 'Sesion expirada. Por favor, inicia sesion nuevamente.'
      case 403:
        return 'No tienes permisos para realizar esta accion.'
      case 404:
        return 'El recurso solicitado no fue encontrado.'
      case 409:
        return 'Conflicto: el recurso ya existe o esta en uso.'
      case 422:
        return 'Error de validacion. Verifica los datos ingresados.'
      case 429:
        return 'Demasiadas solicitudes. Espera un momento e intenta de nuevo.'
      case 500:
        return 'Error interno del servidor. Intenta mas tarde.'
      case 502:
      case 503:
      case 504:
        return 'El servidor no esta disponible. Intenta mas tarde.'
      default:
        return error.message || 'Error de conexion con el servidor.'
    }
  }

  // Handle standard Error objects
  if (error instanceof Error) {
    return error.message
  }

  // Handle string errors
  if (typeof error === 'string') {
    return error
  }

  // Default fallback
  return 'Ha ocurrido un error inesperado.'
}

/**
 * Parse error into standardized AppError structure
 */
export function parseError(error: unknown): AppError {
  if (error instanceof AxiosError) {
    const response = error.response?.data as ApiErrorResponse | undefined
    const details: string[] = []

    if (response?.detail && Array.isArray(response.detail)) {
      details.push(...response.detail.map((d) => d.msg))
    }

    return {
      message: extractErrorMessage(error),
      status: error.response?.status,
      code: error.code,
      details: details.length > 0 ? details : undefined,
    }
  }

  return {
    message: extractErrorMessage(error),
  }
}

/**
 * Handle error with toast notification
 */
export function handleError(
  error: unknown,
  options?: {
    defaultMessage?: string
    showToast?: boolean
    logError?: boolean
  }
): AppError {
  const { defaultMessage, showToast = true, logError = true } = options || {}

  const parsedError = parseError(error)
  const message = defaultMessage || parsedError.message

  if (logError) {
    console.error('[Error]', {
      message,
      status: parsedError.status,
      code: parsedError.code,
      details: parsedError.details,
      originalError: error,
    })
  }

  if (showToast) {
    toast.error(message)
  }

  return { ...parsedError, message }
}

/**
 * Handle mutation error (for React Query onError callbacks)
 */
export function handleMutationError(error: unknown, context?: string): void {
  const contextPrefix = context ? `Error al ${context}: ` : ''
  const parsedError = parseError(error)

  console.error(`[Mutation Error]${context ? ` (${context})` : ''}`, error)

  toast.error(`${contextPrefix}${parsedError.message}`)
}

/**
 * Check if error is a network error
 */
export function isNetworkError(error: unknown): boolean {
  if (error instanceof AxiosError) {
    return !error.response && error.code === 'ERR_NETWORK'
  }
  return false
}

/**
 * Check if error is an authentication error
 */
export function isAuthError(error: unknown): boolean {
  if (error instanceof AxiosError) {
    return error.response?.status === 401
  }
  return false
}

/**
 * Check if error is a validation error
 */
export function isValidationError(error: unknown): boolean {
  if (error instanceof AxiosError) {
    return error.response?.status === 422 || error.response?.status === 400
  }
  return false
}

/**
 * Check if error is a not found (404) error
 */
export function isNotFoundError(error: unknown): boolean {
  if (error instanceof AxiosError) {
    return error.response?.status === 404
  }
  return false
}

/**
 * Get field-specific validation errors from API response
 */
export function getFieldErrors(error: unknown): Record<string, string> {
  const fieldErrors: Record<string, string> = {}

  if (error instanceof AxiosError) {
    const response = error.response?.data as ApiErrorResponse | undefined

    if (response?.detail && Array.isArray(response.detail)) {
      response.detail.forEach((d) => {
        // FastAPI validation errors include location info
        const fieldName = (d as { loc?: string[] }).loc?.slice(-1)[0]
        if (fieldName) {
          fieldErrors[fieldName] = d.msg
        }
      })
    }
  }

  return fieldErrors
}