/**
 * Content & Questions Data Fetching Hooks
 * React Query hooks for content generation and question management
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { AxiosError } from 'axios'
import { toast } from 'sonner'
import { contentService, workflowService } from '@/services/contentService'
import { queryKeys, invalidateKeys } from '@/lib/query-client'
import { handleMutationError } from '@/lib/error-handler'
import type { Workflow, ExerciseGenerationConfig, QuestionGenerationConfig } from '@/types'

// ============================================================================
// Content Hooks
// ============================================================================

/**
 * Fetch content for a unit
 */
export function useUnitContent(unitId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.units.content(unitId!),
    queryFn: () => contentService.getContent(unitId!),
    enabled: !!unitId,
    // Content might not exist yet, so treat 404 gracefully
    retry: (failureCount, error) => {
      if (error instanceof AxiosError && error.response?.status === 404) return false
      return failureCount < 2
    },
  })
}

/**
 * Generate content for a unit
 */
export function useGenerateContent() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      unitId,
      additionalContext,
    }: {
      unitId: string
      additionalContext?: string
    }) => contentService.generateContent(unitId, additionalContext),
    onSuccess: (_, { unitId }) => {
      // Invalidate unit content to refetch when ready
      invalidateKeys.unitContent(queryClient, unitId)
      invalidateKeys.allWorkflows(queryClient)
      toast.success('Generacion de contenido iniciada')
    },
    onError: (error) => {
      handleMutationError(error, 'iniciar generacion de contenido')
    },
  })
}

/**
 * Regenerate content for a unit
 */
export function useRegenerateContent() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (unitId: string) => contentService.regenerateContent(unitId),
    onSuccess: (_, unitId) => {
      invalidateKeys.unitContent(queryClient, unitId)
      invalidateKeys.allWorkflows(queryClient)
      toast.success('Regeneracion de contenido iniciada')
    },
    onError: (error) => {
      handleMutationError(error, 'regenerar contenido')
    },
  })
}

/**
 * Regenerate PDF for content
 */
export function useRegeneratePdf() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (contentId: string) => contentService.regeneratePdf(contentId),
    onSuccess: () => {
      invalidateKeys.allWorkflows(queryClient)
      toast.success('Regeneracion de PDF iniciada')
    },
    onError: (error) => {
      handleMutationError(error, 'regenerar PDF')
    },
  })
}

/**
 * Generate all content for a subject
 */
export function useGenerateAllContent() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (subjectId: string) => contentService.generateAllContent(subjectId),
    onSuccess: (response, subjectId) => {
      // Invalidate all units for this subject
      queryClient.invalidateQueries({
        queryKey: queryKeys.subjects.units(subjectId),
      })
      invalidateKeys.allWorkflows(queryClient)
      toast.success(`Generacion de contenido iniciada para ${response.total_units} unidades`)
    },
    onError: (error) => {
      handleMutationError(error, 'generar todo el contenido')
    },
  })
}

// ============================================================================
// Question Hooks
// ============================================================================

/**
 * Fetch question bank for a unit
 */
export function useUnitQuestions(unitId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.units.questions(unitId!),
    queryFn: () => contentService.getQuestionBank(unitId!),
    enabled: !!unitId,
    // Questions might not exist yet
    retry: (failureCount, error) => {
      if (error instanceof AxiosError && error.response?.status === 404) return false
      return failureCount < 2
    },
  })
}

/**
 * Generate questions for a unit
 */
export function useGenerateQuestions() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      unitId,
      config,
    }: {
      unitId: string
      config?: {
        quantity?: number
        question_types?: string[]
        difficulty_distribution?: Record<string, number>
      }
    }) => contentService.generateQuestions(unitId, config),
    onSuccess: (_, { unitId }) => {
      invalidateKeys.unitQuestions(queryClient, unitId)
      invalidateKeys.allWorkflows(queryClient)
      toast.success('Generacion de preguntas iniciada')
    },
    onError: (error) => {
      handleMutationError(error, 'generar preguntas')
    },
  })
}

/**
 * Regenerate GIFT file for question bank
 */
export function useRegenerateGift() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (questionBankId: string) =>
      contentService.regenerateGift(questionBankId),
    onSuccess: () => {
      invalidateKeys.allWorkflows(queryClient)
      toast.success('Regeneracion de archivo GIFT iniciada')
    },
    onError: (error) => {
      handleMutationError(error, 'regenerar GIFT')
    },
  })
}

/**
 * Generate all questions for a subject
 */
export function useGenerateAllQuestions() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      subjectId,
      config,
    }: {
      subjectId: string
      config?: QuestionGenerationConfig
    }) => contentService.generateAllQuestions(subjectId, config),
    onSuccess: (response, { subjectId }) => {
      queryClient.invalidateQueries({
        queryKey: queryKeys.subjects.units(subjectId),
      })
      invalidateKeys.allWorkflows(queryClient)
      toast.success(`Generacion de preguntas iniciada para ${response.total_units} unidades`)
    },
    onError: (error) => {
      handleMutationError(error, 'generar todas las preguntas')
    },
  })
}

// ============================================================================
// Exercise Hooks
// ============================================================================

/**
 * Fetch exercise bank for a unit
 */
export function useUnitExercises(unitId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.units.exercises(unitId!),
    queryFn: () => contentService.getExerciseBank(unitId!),
    enabled: !!unitId,
    // Exercises might not exist yet
    retry: (failureCount, error) => {
      if (error instanceof AxiosError && error.response?.status === 404) return false
      return failureCount < 2
    },
  })
}

/**
 * Generate exercises for a unit
 */
export function useGenerateExercises() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      unitId,
      config,
    }: {
      unitId: string
      config?: ExerciseGenerationConfig
    }) => contentService.generateExercises(unitId, config),
    onSuccess: (_, { unitId }) => {
      invalidateKeys.unitExercises(queryClient, unitId)
      invalidateKeys.allWorkflows(queryClient)
      toast.success('Generacion de ejercicios iniciada')
    },
    onError: (error) => {
      handleMutationError(error, 'generar ejercicios')
    },
  })
}

/**
 * Generate all exercises for a subject
 */
export function useGenerateAllExercises() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      subjectId,
      config,
    }: {
      subjectId: string
      config?: ExerciseGenerationConfig
    }) => contentService.generateAllExercises(subjectId, config),
    onSuccess: (response, { subjectId }) => {
      queryClient.invalidateQueries({
        queryKey: queryKeys.subjects.units(subjectId),
      })
      invalidateKeys.allWorkflows(queryClient)
      toast.success(`Generacion de ejercicios iniciada para ${response.total_units} unidades`)
    },
    onError: (error) => {
      handleMutationError(error, 'generar todos los ejercicios')
    },
  })
}

// ============================================================================
// Workflow Hooks
// ============================================================================

export interface WorkflowsQueryParams {
  page?: number
  size?: number
  status?: string
  type?: string
  subject_id?: string
}

/**
 * Fetch paginated list of workflows
 */
export function useWorkflows(params?: WorkflowsQueryParams) {
  return useQuery({
    queryKey: queryKeys.workflows.list(params),
    queryFn: () => workflowService.getWorkflows(params),
  })
}

/**
 * Fetch a single workflow
 */
export function useWorkflow(id: string | undefined) {
  return useQuery({
    queryKey: queryKeys.workflows.detail(id!),
    queryFn: () => workflowService.getWorkflow(id!),
    enabled: !!id,
  })
}

/**
 * Poll workflow status (for active workflows)
 */
export function useWorkflowStatus(
  id: string | undefined,
  options?: { enabled?: boolean; refetchInterval?: number }
) {
  const { enabled = true, refetchInterval = 3000 } = options ?? {}

  return useQuery({
    queryKey: queryKeys.workflows.status(id!),
    queryFn: () => workflowService.getWorkflow(id!),
    enabled: !!id && enabled,
    refetchInterval: (query) => {
      const workflow = query.state.data as Workflow | undefined
      // Stop polling when workflow is completed or failed
      if (workflow?.status === 'completed' || workflow?.status === 'failed') {
        return false
      }
      return refetchInterval
    },
  })
}

/**
 * Retry a failed workflow
 */
export function useRetryWorkflow() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (id: string) => workflowService.retryWorkflow(id),
    onSuccess: (workflow) => {
      queryClient.setQueryData(queryKeys.workflows.detail(workflow.id), workflow)
      invalidateKeys.allWorkflows(queryClient)
      toast.success('Reintento de workflow iniciado')
    },
    onError: (error) => {
      handleMutationError(error, 'reintentar workflow')
    },
  })
}

/**
 * Cancel a running workflow
 */
export function useCancelWorkflow() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (id: string) => workflowService.cancelWorkflow(id),
    onSuccess: (_, cancelledId) => {
      queryClient.invalidateQueries({
        queryKey: queryKeys.workflows.detail(cancelledId),
      })
      invalidateKeys.allWorkflows(queryClient)
      toast.success('Workflow cancelado')
    },
    onError: (error) => {
      handleMutationError(error, 'cancelar workflow')
    },
  })
}

// ============================================================================
// Combined Hooks
// ============================================================================

/**
 * Hook to manage unit content and questions together
 */
export function useUnitContentAndQuestions(unitId: string | undefined) {
  const contentQuery = useUnitContent(unitId)
  const questionsQuery = useUnitQuestions(unitId)

  return {
    content: {
      data: contentQuery.data,
      isLoading: contentQuery.isLoading,
      error: contentQuery.error,
      hasContent: !!contentQuery.data,
    },
    questions: {
      data: questionsQuery.data,
      isLoading: questionsQuery.isLoading,
      error: questionsQuery.error,
      hasQuestions: !!questionsQuery.data?.questions?.length,
      count: questionsQuery.data?.questions?.length ?? 0,
    },
    isLoading: contentQuery.isLoading || questionsQuery.isLoading,
    // Can generate questions only if content exists
    canGenerateQuestions: !!contentQuery.data && !questionsQuery.isLoading,
  }
}
