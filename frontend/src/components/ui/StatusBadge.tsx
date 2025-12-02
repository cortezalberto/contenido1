/**
 * Status Badge Components
 * Centralized status display components for consistent UI across the application
 */

import { memo } from 'react'
import { CheckCircle, Loader2, AlertCircle, Clock, FileText, Send } from 'lucide-react'
import { Badge } from './Badge'
import type { SubjectStatus, UnitStatus } from '@/types'

// ============================================================================
// Subject Status Badge
// ============================================================================

interface SubjectStatusBadgeProps {
  status: SubjectStatus | string
}

/**
 * Displays a badge for subject status with appropriate color and label
 */
export const SubjectStatusBadge = memo(function SubjectStatusBadge({
  status,
}: SubjectStatusBadgeProps) {
  switch (status) {
    case 'completed':
      return <Badge variant="success">Completado</Badge>
    case 'published':
      return <Badge variant="primary">Publicado</Badge>
    case 'in_progress':
    case 'generating':
      return <Badge variant="warning">En progreso</Badge>
    case 'error':
      return <Badge variant="danger">Error</Badge>
    case 'prompt_defined':
      return <Badge variant="info">Prompt definido</Badge>
    default:
      return <Badge>Borrador</Badge>
  }
})

// ============================================================================
// Unit Status Icon
// ============================================================================

interface UnitStatusIconProps {
  status: UnitStatus | string
  className?: string
}

/**
 * Displays an icon representing unit status
 */
export const UnitStatusIcon = memo(function UnitStatusIcon({
  status,
  className = 'h-5 w-5',
}: UnitStatusIconProps) {
  switch (status) {
    case 'completed':
    case 'content_ready':
    case 'complete':
      return <CheckCircle className={`${className} text-green-500`} />
    case 'generating':
    case 'in_progress':
      return <Loader2 className={`${className} text-yellow-500 animate-spin`} />
    case 'error':
      return <AlertCircle className={`${className} text-red-500`} />
    case 'pending':
    case 'empty':
      return <div className={`${className} rounded-full border-2 border-gray-300`} />
    case 'draft':
      return <FileText className={`${className} text-gray-400`} />
    default:
      return <Clock className={`${className} text-gray-400`} />
  }
})

// ============================================================================
// Unit Status Badge
// ============================================================================

interface UnitStatusBadgeProps {
  status: UnitStatus | string
}

/**
 * Displays a badge for unit status with appropriate color and label
 */
export const UnitStatusBadge = memo(function UnitStatusBadge({
  status,
}: UnitStatusBadgeProps) {
  switch (status) {
    case 'completed':
    case 'content_ready':
    case 'complete':
      return <Badge variant="success">Completado</Badge>
    case 'generating':
    case 'in_progress':
      return <Badge variant="warning">Generando</Badge>
    case 'error':
      return <Badge variant="danger">Error</Badge>
    case 'pending':
    case 'empty':
      return <Badge>Pendiente</Badge>
    case 'draft':
      return <Badge variant="secondary">Borrador</Badge>
    default:
      return <Badge>{status}</Badge>
  }
})

// ============================================================================
// Generation Status Badge
// ============================================================================

interface GenerationStatusBadgeProps {
  status: string
  showIcon?: boolean
}

/**
 * Displays a badge for content generation workflow status
 */
export const GenerationStatusBadge = memo(function GenerationStatusBadge({
  status,
  showIcon = true,
}: GenerationStatusBadgeProps) {
  const getStatusConfig = () => {
    switch (status) {
      case 'success':
      case 'completed':
        return {
          variant: 'success' as const,
          label: 'Completado',
          icon: <CheckCircle className="h-3 w-3 mr-1" />,
        }
      case 'running':
      case 'pending':
      case 'in_progress':
        return {
          variant: 'warning' as const,
          label: 'En proceso',
          icon: <Loader2 className="h-3 w-3 mr-1 animate-spin" />,
        }
      case 'failed':
      case 'error':
        return {
          variant: 'danger' as const,
          label: 'Error',
          icon: <AlertCircle className="h-3 w-3 mr-1" />,
        }
      case 'queued':
        return {
          variant: 'secondary' as const,
          label: 'En cola',
          icon: <Clock className="h-3 w-3 mr-1" />,
        }
      case 'sent':
        return {
          variant: 'info' as const,
          label: 'Enviado',
          icon: <Send className="h-3 w-3 mr-1" />,
        }
      default:
        return {
          variant: 'default' as const,
          label: status,
          icon: null,
        }
    }
  }

  const config = getStatusConfig()

  return (
    <Badge variant={config.variant}>
      {showIcon && config.icon}
      {config.label}
    </Badge>
  )
})

// ============================================================================
// Unit Color Indicator (3-color system from CLAUDE.md)
// ============================================================================

interface UnitColorIndicatorProps {
  hasLearningContext: boolean
  hasGeneratedContent: boolean
  size?: 'sm' | 'md' | 'lg'
}

/**
 * Visual indicator using the 3-color system:
 * - RED: No learning_context - cannot proceed to generation
 * - YELLOW: Has learning_context but no generated content yet
 * - GREEN: Has generated content
 */
export const UnitColorIndicator = memo(function UnitColorIndicator({
  hasLearningContext,
  hasGeneratedContent,
  size = 'md',
}: UnitColorIndicatorProps) {
  const sizeClasses = {
    sm: 'h-2 w-2',
    md: 'h-3 w-3',
    lg: 'h-4 w-4',
  }

  const getColorClass = () => {
    if (hasGeneratedContent) return 'bg-green-500'
    if (hasLearningContext) return 'bg-yellow-500'
    return 'bg-red-500'
  }

  const getTitle = () => {
    if (hasGeneratedContent) return 'Contenido generado'
    if (hasLearningContext) return 'Listo para generar'
    return 'Sin contexto de aprendizaje'
  }

  return (
    <div
      className={`${sizeClasses[size]} rounded-full ${getColorClass()}`}
      title={getTitle()}
      aria-label={getTitle()}
    />
  )
})