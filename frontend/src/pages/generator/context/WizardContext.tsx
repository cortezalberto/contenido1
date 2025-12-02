/**
 * Wizard Context
 * Provides wizard state and actions to all child components
 * Eliminates prop drilling through Step components
 */

import { createContext, useContext, useCallback, useMemo, useState, type ReactNode } from 'react'
import { useWizardState, type GenerationResults, type GenerationResult } from '../hooks/useWizardState'
import type { WizardData, Unit, Subject } from '@/types'

// ============================================================================
// Context Types
// ============================================================================

export interface WizardContextValue {
  // State
  currentStep: number
  data: WizardData
  selectedUnit: Unit | null
  selectedSubject: Subject | null
  isGenerating: boolean
  generationResults: GenerationResults

  // LLM Credentials (transient, not persisted)
  llmProvider: string
  llmApiKey: string

  // Navigation
  setStep: (step: number) => void
  nextStep: () => void
  prevStep: () => void
  canProceed: () => boolean

  // Data Updates
  updateData: (updates: Partial<WizardData>) => void
  setSelectedUnit: (unit: Unit | null) => void
  setSelectedSubject: (subject: Subject | null) => void
  setLlmProvider: (provider: string) => void
  setLlmApiKey: (key: string) => void

  // Generation
  setIsGenerating: (isGenerating: boolean) => void
  updateGenerationResult: (type: keyof GenerationResults, result: GenerationResult) => void

  // Reset
  resetWizard: () => void

  // Computed
  selectedProducts: string[]
  hasValidCredentials: boolean
}

// ============================================================================
// Context
// ============================================================================

const WizardContext = createContext<WizardContextValue | null>(null)

// ============================================================================
// Provider
// ============================================================================

interface WizardProviderProps {
  children: ReactNode
}

export function WizardProvider({ children }: WizardProviderProps) {
  const wizardState = useWizardState()

  // Additional state not in useWizardState
  const [selectedSubject, setSelectedSubjectState] = useState<Subject | null>(null)
  const [llmProvider, setLlmProviderState] = useState('')
  const [llmApiKey, setLlmApiKeyState] = useState('')

  // Wrapped setters for consistency
  const setSelectedSubject = useCallback((subject: Subject | null) => {
    setSelectedSubjectState(subject)
  }, [])

  const setLlmProvider = useCallback((provider: string) => {
    setLlmProviderState(provider)
  }, [])

  const setLlmApiKey = useCallback((key: string) => {
    setLlmApiKeyState(key)
  }, [])

  // Computed values
  const selectedProducts = useMemo(() => {
    const products: string[] = []
    if (wizardState.data.generate_theory) products.push('Teoria')
    if (wizardState.data.generate_exercises) products.push('Ejercicios')
    if (wizardState.data.generate_mcq) products.push('MCQ')
    if (wizardState.data.generate_video_script) products.push('Video')
    return products
  }, [wizardState.data])

  const hasValidCredentials = useMemo(() => {
    return !!llmProvider && !!llmApiKey && llmApiKey.length >= 10
  }, [llmProvider, llmApiKey])

  // Enhanced reset that clears all state
  const resetWizard = useCallback(() => {
    wizardState.resetWizard()
    setSelectedSubjectState(null)
    setLlmProviderState('')
    setLlmApiKeyState('')
  }, [wizardState])

  const value: WizardContextValue = {
    // State from hook
    currentStep: wizardState.currentStep,
    data: wizardState.data,
    selectedUnit: wizardState.selectedUnit,
    isGenerating: wizardState.isGenerating,
    generationResults: wizardState.generationResults,

    // Additional state
    selectedSubject,
    llmProvider,
    llmApiKey,

    // Navigation
    setStep: wizardState.setStep,
    nextStep: wizardState.nextStep,
    prevStep: wizardState.prevStep,
    canProceed: wizardState.canProceed,

    // Data Updates
    updateData: wizardState.updateData,
    setSelectedUnit: wizardState.setSelectedUnit,
    setSelectedSubject,
    setLlmProvider,
    setLlmApiKey,

    // Generation
    setIsGenerating: wizardState.setIsGenerating,
    updateGenerationResult: wizardState.updateGenerationResult,

    // Reset
    resetWizard,

    // Computed
    selectedProducts,
    hasValidCredentials,
  }

  return (
    <WizardContext.Provider value={value}>
      {children}
    </WizardContext.Provider>
  )
}

// ============================================================================
// Hook
// ============================================================================

export function useWizardContext(): WizardContextValue {
  const context = useContext(WizardContext)
  if (!context) {
    throw new Error('useWizardContext must be used within a WizardProvider')
  }
  return context
}
