/**
 * Status Helpers
 * Centralized utility functions for determining unit and subject status
 * Used across UI components for consistent status visualization
 */

import type { Unit, Subject, SubjectStatus, UnitStatus } from '@/types'

// ============================================================================
// Unit Status (3-color system)
// ============================================================================

/**
 * Unit status levels for the 3-color system
 * - RED: No learning context (cannot proceed to generation)
 * - YELLOW: Has learning context but no generated content
 * - GREEN: Has generated content
 */
export type UnitStatusLevel = 'red' | 'yellow' | 'green'

/**
 * Determines the unit status level based on content and learning context
 */
export function getUnitStatusLevel(unit: Unit): UnitStatusLevel {
  if (unit.has_content) return 'green'
  if (unit.learning_context) return 'yellow'
  return 'red'
}

/**
 * CSS classes for unit status badge background
 */
export function getUnitStatusBgClass(unit: Unit): string {
  switch (getUnitStatusLevel(unit)) {
    case 'green':
      return 'bg-green-100 text-green-700'
    case 'yellow':
      return 'bg-yellow-100 text-yellow-700'
    case 'red':
      return 'bg-red-100 text-red-700'
  }
}

/**
 * CSS classes for unit status text/icon color
 */
export function getUnitStatusTextClass(unit: Unit): string {
  switch (getUnitStatusLevel(unit)) {
    case 'green':
      return 'text-green-600'
    case 'yellow':
      return 'text-yellow-600'
    case 'red':
      return 'text-red-400'
  }
}

/**
 * Get tooltip/title text for unit status
 */
export function getUnitStatusTooltip(unit: Unit): string {
  switch (getUnitStatusLevel(unit)) {
    case 'green':
      return 'Contenido generado'
    case 'yellow':
      return 'Contexto de aprendizaje configurado'
    case 'red':
      return 'Agregar objetivos y contenidos'
  }
}

/**
 * Check if unit can proceed to content generation
 * Unit must have learning_context to be "ready"
 */
export function canUnitProceed(unit: Unit | null | undefined): boolean {
  return !!unit?.learning_context
}

// ============================================================================
// Subject Status
// ============================================================================

/**
 * CSS classes for subject status badge
 */
export function getSubjectStatusBadgeClass(status: SubjectStatus): string {
  switch (status) {
    case 'draft':
      return 'bg-gray-100 text-gray-700'
    case 'in_progress':
      return 'bg-blue-100 text-blue-700'
    case 'completed':
      return 'bg-green-100 text-green-700'
    case 'published':
      return 'bg-purple-100 text-purple-700'
  }
}

/**
 * Human-readable label for subject status
 */
export function getSubjectStatusLabel(status: SubjectStatus): string {
  switch (status) {
    case 'draft':
      return 'Borrador'
    case 'in_progress':
      return 'En Progreso'
    case 'completed':
      return 'Completado'
    case 'published':
      return 'Publicado'
  }
}

// ============================================================================
// Unit Generation Status
// ============================================================================

/**
 * CSS classes for unit generation status
 */
export function getUnitGenerationStatusBadgeClass(status: UnitStatus): string {
  switch (status) {
    case 'pending':
      return 'bg-gray-100 text-gray-700'
    case 'generating':
      return 'bg-blue-100 text-blue-700'
    case 'completed':
      return 'bg-green-100 text-green-700'
    case 'error':
      return 'bg-red-100 text-red-700'
  }
}

/**
 * Human-readable label for unit generation status
 */
export function getUnitGenerationStatusLabel(status: UnitStatus): string {
  switch (status) {
    case 'pending':
      return 'Pendiente'
    case 'generating':
      return 'Generando'
    case 'completed':
      return 'Completado'
    case 'error':
      return 'Error'
  }
}

// ============================================================================
// Generation Progress Status
// ============================================================================

export type GenerationProgressStatus = 'pending' | 'generating' | 'success' | 'error'

/**
 * CSS classes for generation progress badge
 */
export function getGenerationProgressBadgeClass(status: GenerationProgressStatus): {
  bg: string
  text: string
} {
  switch (status) {
    case 'pending':
      return { bg: 'bg-gray-100', text: 'text-gray-700' }
    case 'generating':
      return { bg: 'bg-blue-100', text: 'text-blue-700' }
    case 'success':
      return { bg: 'bg-green-100', text: 'text-green-700' }
    case 'error':
      return { bg: 'bg-red-100', text: 'text-red-700' }
  }
}

// ============================================================================
// Subject Progress Calculation
// ============================================================================

/**
 * Calculate progress percentage for a subject based on units
 */
export function calculateSubjectProgress(subject: Subject): number {
  if (!subject.num_units || subject.num_units === 0) return 0
  const completed = subject.units_completed ?? 0
  return Math.round((completed / subject.num_units) * 100)
}

/**
 * Get progress color class based on percentage
 */
export function getProgressColorClass(percentage: number): string {
  if (percentage === 100) return 'bg-green-500'
  if (percentage >= 75) return 'bg-green-400'
  if (percentage >= 50) return 'bg-yellow-400'
  if (percentage >= 25) return 'bg-orange-400'
  return 'bg-gray-300'
}