/**
 * Generator Hooks - React Query hooks for criterios2 entities
 * Handles unit profiles, prompt templates, video scripts, and generation history
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import {
  unitProfileService,
  promptTemplateService,
  videoScriptService,
  generationHistoryService,
  contentGenerationService,
  type PromptTemplateFilters,
} from '@/services/generatorService'
import { queryKeys, invalidateKeys } from '@/lib/query-client'
import { handleMutationError, isNotFoundError } from '@/lib/error-handler'
import type {
  UnitProfileFormData,
  PromptTemplateFormData,
  VideoScriptConfig,
  ArtifactType,
  TheoryGenerationRequest,
  ExercisesGenerationRequest,
  MCQGenerationRequest,
  VideoScriptGenerationRequest,
} from '@/types'

// ============================================================================
// Unit Profile Hooks
// ============================================================================

/**
 * Fetch unit profile
 */
export function useUnitProfile(unitId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.units.profile(unitId!),
    queryFn: () => unitProfileService.getProfile(unitId!),
    enabled: !!unitId,
    retry: (failureCount, error: unknown) => {
      // Don't retry on 404 (profile not configured)
      if (isNotFoundError(error)) return false
      return failureCount < 2
    },
  })
}

/**
 * Create or update unit profile
 */
export function useUpsertUnitProfile() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ unitId, data }: { unitId: string; data: UnitProfileFormData }) =>
      unitProfileService.upsertProfile(unitId, data),
    onSuccess: (profile, { unitId }) => {
      queryClient.setQueryData(queryKeys.units.profile(unitId), profile)
      toast.success('Perfil de unidad guardado')
    },
    onError: (error) => {
      handleMutationError(error, 'guardar perfil de unidad')
    },
  })
}

/**
 * Partially update unit profile
 */
export function usePatchUnitProfile() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      unitId,
      data,
    }: {
      unitId: string
      data: Partial<UnitProfileFormData>
    }) => unitProfileService.patchProfile(unitId, data),
    onSuccess: (profile, { unitId }) => {
      queryClient.setQueryData(queryKeys.units.profile(unitId), profile)
      toast.success('Perfil de unidad actualizado')
    },
    onError: (error) => {
      handleMutationError(error, 'actualizar perfil de unidad')
    },
  })
}

/**
 * Delete unit profile
 */
export function useDeleteUnitProfile() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (unitId: string) => unitProfileService.deleteProfile(unitId),
    onSuccess: (_, unitId) => {
      queryClient.removeQueries({ queryKey: queryKeys.units.profile(unitId) })
      toast.success('Perfil de unidad eliminado')
    },
    onError: (error) => {
      handleMutationError(error, 'eliminar perfil de unidad')
    },
  })
}

// ============================================================================
// Prompt Template Hooks
// ============================================================================

/**
 * Fetch prompt templates with optional filtering
 */
export function usePromptTemplates(filters?: PromptTemplateFilters) {
  return useQuery({
    queryKey: queryKeys.promptTemplates.list(filters),
    queryFn: () => promptTemplateService.listTemplates(filters),
  })
}

/**
 * Fetch global templates only
 */
export function useGlobalPromptTemplates() {
  return useQuery({
    queryKey: queryKeys.promptTemplates.global(),
    queryFn: () => promptTemplateService.listGlobalTemplates(),
  })
}

/**
 * Fetch a single template
 */
export function usePromptTemplate(templateId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.promptTemplates.detail(templateId!),
    queryFn: () => promptTemplateService.getTemplate(templateId!),
    enabled: !!templateId,
  })
}

/**
 * Create a prompt template
 */
export function useCreatePromptTemplate() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (data: PromptTemplateFormData) =>
      promptTemplateService.createTemplate(data),
    onSuccess: (template) => {
      invalidateKeys.allPromptTemplates(queryClient)
      toast.success(`Plantilla "${template.name}" creada`)
    },
    onError: (error) => {
      handleMutationError(error, 'crear plantilla')
    },
  })
}

/**
 * Update a prompt template
 */
export function useUpdatePromptTemplate() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      templateId,
      data,
    }: {
      templateId: string
      data: Partial<PromptTemplateFormData>
    }) => promptTemplateService.updateTemplate(templateId, data),
    onSuccess: (template) => {
      queryClient.setQueryData(queryKeys.promptTemplates.detail(template.id), template)
      invalidateKeys.allPromptTemplates(queryClient)
      toast.success(`Plantilla "${template.name}" actualizada`)
    },
    onError: (error) => {
      handleMutationError(error, 'actualizar plantilla')
    },
  })
}

/**
 * Delete a prompt template
 */
export function useDeletePromptTemplate() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (templateId: string) => promptTemplateService.deleteTemplate(templateId),
    onSuccess: (_, templateId) => {
      queryClient.removeQueries({ queryKey: queryKeys.promptTemplates.detail(templateId) })
      invalidateKeys.allPromptTemplates(queryClient)
      toast.success('Plantilla eliminada')
    },
    onError: (error) => {
      handleMutationError(error, 'eliminar plantilla')
    },
  })
}

// ============================================================================
// Video Script Hooks
// ============================================================================

/**
 * Fetch video script for a unit
 */
export function useVideoScript(unitId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.units.videoScript(unitId!),
    queryFn: () => videoScriptService.getScript(unitId!),
    enabled: !!unitId,
    retry: (failureCount, error: unknown) => {
      // Don't retry on 404 (script not generated)
      if (isNotFoundError(error)) return false
      return failureCount < 2
    },
  })
}

/**
 * Create or update video script
 */
export function useUpsertVideoScript() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      unitId,
      data,
    }: {
      unitId: string
      data: VideoScriptConfig & { script_content: string }
    }) => videoScriptService.upsertScript(unitId, data),
    onSuccess: (script, { unitId }) => {
      queryClient.setQueryData(queryKeys.units.videoScript(unitId), script)
      toast.success('Guion de video guardado')
    },
    onError: (error) => {
      handleMutationError(error, 'guardar guion de video')
    },
  })
}

/**
 * Delete video script
 */
export function useDeleteVideoScript() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (unitId: string) => videoScriptService.deleteScript(unitId),
    onSuccess: (_, unitId) => {
      queryClient.removeQueries({ queryKey: queryKeys.units.videoScript(unitId) })
      toast.success('Guion de video eliminado')
    },
    onError: (error) => {
      handleMutationError(error, 'eliminar guion de video')
    },
  })
}

// ============================================================================
// Generation History Hooks
// ============================================================================

/**
 * Fetch generation history for a unit
 */
export function useGenerationHistory(
  unitId: string | undefined,
  artifactType?: ArtifactType
) {
  return useQuery({
    queryKey: queryKeys.units.history(unitId!, artifactType),
    queryFn: () => generationHistoryService.getHistory(unitId!, artifactType),
    enabled: !!unitId,
  })
}

/**
 * Fetch official version of an artifact
 */
export function useOfficialVersion(
  unitId: string | undefined,
  artifactType: ArtifactType
) {
  return useQuery({
    queryKey: [...queryKeys.units.history(unitId!, artifactType), 'official'] as const,
    queryFn: () => generationHistoryService.getOfficialVersion(unitId!, artifactType),
    enabled: !!unitId,
    retry: (failureCount, error: unknown) => {
      // Don't retry on 404 (no official version)
      if (isNotFoundError(error)) return false
      return failureCount < 2
    },
  })
}

/**
 * Fetch a single history entry
 */
export function useHistoryEntry(historyId: string | undefined) {
  return useQuery({
    queryKey: ['history', historyId] as const,
    queryFn: () => generationHistoryService.getEntry(historyId!),
    enabled: !!historyId,
  })
}

/**
 * Create a history entry
 */
export function useCreateHistoryEntry() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      unitId,
      data,
    }: {
      unitId: string
      data: {
        artifact_type: ArtifactType
        content_snapshot: Record<string, unknown>
        llm_provider: string
        llm_model: string
        parameters_used: Record<string, unknown>
        prompt_used?: string
      }
    }) => generationHistoryService.createEntry(unitId, data),
    onSuccess: (_, { unitId }) => {
      invalidateKeys.unitHistory(queryClient, unitId)
      toast.success('Entrada de historial creada')
    },
    onError: (error) => {
      handleMutationError(error, 'guardar historial de generacion')
    },
  })
}

/**
 * Mark a history entry as official
 */
export function useMarkAsOfficial() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (historyId: string) => generationHistoryService.markAsOfficial(historyId),
    onSuccess: (entry) => {
      invalidateKeys.unitHistory(queryClient, entry.unit_id)
      toast.success('Version marcada como oficial')
    },
    onError: (error) => {
      handleMutationError(error, 'marcar como oficial')
    },
  })
}

/**
 * Delete a history entry
 */
export function useDeleteHistoryEntry() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      historyId,
    }: {
      historyId: string
      unitId: string
    }) => generationHistoryService.deleteEntry(historyId),
    onSuccess: (_, { unitId }) => {
      invalidateKeys.unitHistory(queryClient, unitId)
      toast.success('Entrada de historial eliminada')
    },
    onError: (error) => {
      handleMutationError(error, 'eliminar entrada de historial')
    },
  })
}

// ============================================================================
// Content Generation Hooks (LLM Generation)
// ============================================================================

/**
 * Fetch all artifacts for a unit
 */
export function useUnitArtifacts(unitId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.units.artifacts(unitId!),
    queryFn: () => contentGenerationService.getUnitArtifacts(unitId!),
    enabled: !!unitId,
  })
}

/**
 * Generate theory content for a unit
 */
export function useGenerateTheory() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      unitId,
      request,
    }: {
      unitId: string
      request?: TheoryGenerationRequest
    }) => contentGenerationService.generateTheory(unitId, request),
    onSuccess: (response, { unitId }) => {
      invalidateKeys.unitHistory(queryClient, unitId)
      invalidateKeys.unitArtifacts(queryClient, unitId)
      toast.success(`Apunte generado (v${response.version})`)
    },
    onError: (error) => {
      handleMutationError(error, 'generar apunte')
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
      request,
    }: {
      unitId: string
      request?: ExercisesGenerationRequest
    }) => contentGenerationService.generateExercises(unitId, request),
    onSuccess: (response, { unitId }) => {
      invalidateKeys.unitHistory(queryClient, unitId)
      invalidateKeys.unitArtifacts(queryClient, unitId)
      invalidateKeys.unitExercises(queryClient, unitId)
      toast.success(`Ejercicios generados (v${response.version})`)
    },
    onError: (error) => {
      handleMutationError(error, 'generar ejercicios')
    },
  })
}

/**
 * Generate MCQ questions for a unit
 */
export function useGenerateMCQ() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      unitId,
      request,
    }: {
      unitId: string
      request?: MCQGenerationRequest
    }) => contentGenerationService.generateMCQ(unitId, request),
    onSuccess: (response, { unitId }) => {
      invalidateKeys.unitHistory(queryClient, unitId)
      invalidateKeys.unitArtifacts(queryClient, unitId)
      invalidateKeys.unitQuestions(queryClient, unitId)
      toast.success(`Preguntas generadas (v${response.version})`)
    },
    onError: (error) => {
      handleMutationError(error, 'generar preguntas')
    },
  })
}

/**
 * Generate video script for a unit
 */
export function useGenerateVideoScript() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      unitId,
      request,
    }: {
      unitId: string
      request?: VideoScriptGenerationRequest
    }) => contentGenerationService.generateVideoScript(unitId, request),
    onSuccess: (response, { unitId }) => {
      invalidateKeys.unitHistory(queryClient, unitId)
      invalidateKeys.unitArtifacts(queryClient, unitId)
      invalidateKeys.unitVideoScript(queryClient, unitId)
      toast.success(`Guion de video generado (v${response.version})`)
    },
    onError: (error) => {
      handleMutationError(error, 'generar guion de video')
    },
  })
}