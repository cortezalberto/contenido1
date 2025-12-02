/**
 * Wizard State Management Hook
 * Centralized state management for the content generation wizard
 */

import { useState, useCallback, useMemo } from 'react'
import type { WizardData, Unit } from '@/types'
import { DEFAULT_WIZARD_DATA } from '../constants'

// ============================================================================
// Types
// ============================================================================

export interface WizardState {
  currentStep: number
  data: WizardData
  selectedUnit: Unit | null
  isGenerating: boolean
  generationResults: GenerationResults
  selectedProducts: string[]
}

export interface GenerationResults {
  theory: GenerationResult | null
  exercises: GenerationResult | null
  mcq: GenerationResult | null
  videoScript: GenerationResult | null
}

export interface GenerationResult {
  status: 'pending' | 'generating' | 'success' | 'error'
  content?: unknown
  filePath?: string
  error?: string
  tokensUsed?: number
}

export interface WizardActions {
  setStep: (step: number) => void
  nextStep: () => void
  prevStep: () => void
  updateData: (updates: Partial<WizardData>) => void
  setSelectedUnit: (unit: Unit | null) => void
  setIsGenerating: (isGenerating: boolean) => void
  updateGenerationResult: (type: keyof GenerationResults, result: GenerationResult) => void
  resetWizard: () => void
  canProceed: () => boolean
}

// ============================================================================
// Initial State
// ============================================================================

const INITIAL_GENERATION_RESULTS: GenerationResults = {
  theory: null,
  exercises: null,
  mcq: null,
  videoScript: null,
}

// ============================================================================
// Hook
// ============================================================================

export function useWizardState(): WizardState & WizardActions {
  const [currentStep, setCurrentStep] = useState(1)
  const [data, setData] = useState<WizardData>(DEFAULT_WIZARD_DATA)
  const [selectedUnit, setSelectedUnit] = useState<Unit | null>(null)
  const [isGenerating, setIsGenerating] = useState(false)
  const [generationResults, setGenerationResults] = useState<GenerationResults>(INITIAL_GENERATION_RESULTS)

  // Navigation
  const setStep = useCallback((step: number) => {
    if (step >= 1 && step <= 6) {
      setCurrentStep(step)
    }
  }, [])

  const nextStep = useCallback(() => {
    setCurrentStep((prev) => Math.min(prev + 1, 6))
  }, [])

  const prevStep = useCallback(() => {
    setCurrentStep((prev) => Math.max(prev - 1, 1))
  }, [])

  // Data updates
  const updateData = useCallback((updates: Partial<WizardData>) => {
    setData((prev) => ({ ...prev, ...updates }))
  }, [])

  // Generation results
  const updateGenerationResult = useCallback(
    (type: keyof GenerationResults, result: GenerationResult) => {
      setGenerationResults((prev) => ({ ...prev, [type]: result }))
    },
    []
  )

  // Reset
  const resetWizard = useCallback(() => {
    setCurrentStep(1)
    setData(DEFAULT_WIZARD_DATA)
    setSelectedUnit(null)
    setIsGenerating(false)
    setGenerationResults(INITIAL_GENERATION_RESULTS)
  }, [])

  // Validation for proceeding to next step
  const canProceed = useCallback(() => {
    switch (currentStep) {
      case 1:
        // Step 1: Must have unit selected with learning context
        return !!data.unit_id && !!selectedUnit?.learning_context
      case 2:
        // Step 2: Profile is always valid (has defaults)
        return true
      case 3:
        // Step 3: Must have at least theory selected (it's mandatory)
        return data.generate_theory
      case 4:
        // Step 4: Fine-tune is optional, always can proceed
        return true
      case 5:
        // Step 5: Must have provider and API key configured
        return !!(data as any).provider && !!(data as any).api_key
      case 6:
        // Step 6: Results, no next step
        return false
      default:
        return false
    }
  }, [currentStep, data, selectedUnit])

  // Selected products summary
  const selectedProducts = useMemo(() => {
    const products: string[] = []
    if (data.generate_theory) products.push('Teoria')
    if (data.generate_exercises) products.push('Ejercicios')
    if (data.generate_mcq) products.push('MCQ')
    if (data.generate_video_script) products.push('Video')
    return products
  }, [data])

  return {
    // State
    currentStep,
    data,
    selectedUnit,
    isGenerating,
    generationResults,

    // Computed
    selectedProducts,

    // Actions
    setStep,
    nextStep,
    prevStep,
    updateData,
    setSelectedUnit,
    setIsGenerating,
    updateGenerationResult,
    resetWizard,
    canProceed,
  }
}

// ============================================================================
// Helper Functions
// ============================================================================

/**
 * Get human-readable label for profile values
 */
export function getProfileLabel(key: string, value: string | number | boolean | undefined): string {
  const labels: Record<string, Record<string, string>> = {
    explanation_style: { basic: 'Basico', intermediate: 'Intermedio', advanced: 'Avanzado' },
    pedagogical_approach: { step_by_step: 'Paso a paso', theoretical: 'Teorico', exam_prep: 'Prep. examen' },
    content_type: { theoretical: 'Teorico', programming: 'Programacion', mixed: 'Mixto' },
    theory_style: { formal: 'Formal', didactic: 'Didactico', examples_focused: 'Ejemplos' },
    exercise_types: { conceptual: 'Conceptual', coding: 'Codigo', mixed: 'Mixto' },
    include_solutions: { yes: 'Completas', hints: 'Pistas', no: 'Sin soluciones' },
    mcq_destination: { moodle: 'Moodle', google_forms: 'Google Forms', paper: 'Papel' },
    video_tone: { formal: 'Formal', approachable: 'Cercano', motivational: 'Motivacional' },
    video_focus: { conceptual: 'Conceptual', practical: 'Practico', review: 'Repaso' },
  }

  if (labels[key] && typeof value === 'string') {
    return labels[key][value] || String(value)
  }
  return String(value)
}