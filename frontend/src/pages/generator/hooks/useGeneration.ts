/**
 * Generation Hook
 * Handles the content generation logic for the wizard
 */

import { useState, useCallback } from 'react'
import {
  useGenerateTheory,
  useGenerateExercisesLLM,
  useGenerateMCQ,
  useGenerateVideoScript,
  useUpsertUnitProfile,
} from '@/hooks'
import type { WizardData } from '@/types'

// ============================================================================
// Types
// ============================================================================

export type GenerationStatus = 'pending' | 'generating' | 'success' | 'error'

export interface GenerationProgress {
  theory: GenerationStatus
  exercises: GenerationStatus
  mcq: GenerationStatus
  video_script: GenerationStatus
}

export interface UseGenerationReturn {
  isGenerating: boolean
  generationComplete: boolean
  generationProgress: GenerationProgress
  generationError: string | null
  generate: (unitId: string, wizardData: WizardData, provider: string, apiKey: string) => Promise<void>
  resetGeneration: () => void
}

// ============================================================================
// Initial State
// ============================================================================

const INITIAL_PROGRESS: GenerationProgress = {
  theory: 'pending',
  exercises: 'pending',
  mcq: 'pending',
  video_script: 'pending',
}

// ============================================================================
// Hook
// ============================================================================

export function useGeneration(): UseGenerationReturn {
  const [isGenerating, setIsGenerating] = useState(false)
  const [generationComplete, setGenerationComplete] = useState(false)
  const [generationProgress, setGenerationProgress] = useState<GenerationProgress>(INITIAL_PROGRESS)
  const [generationError, setGenerationError] = useState<string | null>(null)

  // Mutations
  const upsertProfile = useUpsertUnitProfile()
  const generateTheory = useGenerateTheory()
  const generateExercises = useGenerateExercisesLLM()
  const generateMCQ = useGenerateMCQ()
  const generateVideoScript = useGenerateVideoScript()

  const resetGeneration = useCallback(() => {
    setIsGenerating(false)
    setGenerationComplete(false)
    setGenerationProgress(INITIAL_PROGRESS)
    setGenerationError(null)
  }, [])

  const generate = useCallback(
    async (unitId: string, wizardData: WizardData, provider: string, apiKey: string) => {
      setIsGenerating(true)
      setGenerationError(null)
      setGenerationProgress(INITIAL_PROGRESS)

      try {
        // Save profile first
        await upsertProfile.mutateAsync({
          unitId,
          data: wizardData.profile,
        })

        const { profile } = wizardData

        // Generate Theory
        if (wizardData.generate_theory) {
          setGenerationProgress((prev) => ({ ...prev, theory: 'generating' }))
          try {
            await generateTheory.mutateAsync({
              unitId,
              request: {
                depth: profile.theory_depth,
                extension_pages: profile.theory_extension,
                style: profile.theory_style,
                provider,
                api_key: apiKey,
              },
            })
            setGenerationProgress((prev) => ({ ...prev, theory: 'success' }))
          } catch {
            setGenerationProgress((prev) => ({ ...prev, theory: 'error' }))
          }
        }

        // Generate Exercises
        if (wizardData.generate_exercises) {
          setGenerationProgress((prev) => ({ ...prev, exercises: 'generating' }))
          try {
            await generateExercises.mutateAsync({
              unitId,
              request: {
                count: profile.exercise_count,
                types: profile.exercise_types,
                difficulty: profile.exercise_difficulty,
                include_solutions: profile.include_solutions,
                provider,
                api_key: apiKey,
              },
            })
            setGenerationProgress((prev) => ({ ...prev, exercises: 'success' }))
          } catch {
            setGenerationProgress((prev) => ({ ...prev, exercises: 'error' }))
          }
        }

        // Generate MCQ
        if (wizardData.generate_mcq) {
          setGenerationProgress((prev) => ({ ...prev, mcq: 'generating' }))
          try {
            await generateMCQ.mutateAsync({
              unitId,
              request: {
                count: profile.mcq_count,
                destination: profile.mcq_destination,
                include_justification: profile.mcq_include_justification,
                provider,
                api_key: apiKey,
              },
            })
            setGenerationProgress((prev) => ({ ...prev, mcq: 'success' }))
          } catch {
            setGenerationProgress((prev) => ({ ...prev, mcq: 'error' }))
          }
        }

        // Generate Video Script
        if (wizardData.generate_video_script) {
          setGenerationProgress((prev) => ({ ...prev, video_script: 'generating' }))
          try {
            await generateVideoScript.mutateAsync({
              unitId,
              request: {
                duration_minutes: profile.video_duration,
                tone: profile.video_tone,
                focus: profile.video_focus,
                provider,
                api_key: apiKey,
              },
            })
            setGenerationProgress((prev) => ({ ...prev, video_script: 'success' }))
          } catch {
            setGenerationProgress((prev) => ({ ...prev, video_script: 'error' }))
          }
        }

        setGenerationComplete(true)
      } catch (error) {
        console.error('Generation error:', error)
        setGenerationError('Error al comunicarse con el proveedor de LLM. Por favor, intenta de nuevo.')
      } finally {
        setIsGenerating(false)
      }
    },
    [upsertProfile, generateTheory, generateExercises, generateMCQ, generateVideoScript]
  )

  return {
    isGenerating,
    generationComplete,
    generationProgress,
    generationError,
    generate,
    resetGeneration,
  }
}