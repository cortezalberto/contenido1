/**
 * Subject Data Fetching Hooks
 * React Query hooks for subject-related operations
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { subjectService } from '@/services/subjectService'
import { queryKeys, invalidateKeys } from '@/lib/query-client'
import { handleMutationError } from '@/lib/error-handler'
import type { Subject, SubjectFormData, Unit, UnitFormData } from '@/types'

// ============================================================================
// Query Parameter Types
// ============================================================================

export interface SubjectsQueryParams {
  page?: number
  size?: number
  status?: string
  career_id?: string
  search?: string
}

// ============================================================================
// Query Hooks
// ============================================================================

/**
 * Fetch paginated list of subjects
 * When params is undefined, the query is disabled to prevent fetching all subjects
 */
export function useSubjects(params?: SubjectsQueryParams) {
  return useQuery({
    queryKey: queryKeys.subjects.list(params),
    queryFn: () => subjectService.getSubjects(params),
    enabled: params !== undefined,
  })
}

/**
 * Fetch a single subject by ID
 */
export function useSubject(id: string | undefined) {
  return useQuery({
    queryKey: queryKeys.subjects.detail(id!),
    queryFn: () => subjectService.getSubject(id!),
    enabled: !!id,
  })
}

/**
 * Fetch units for a subject
 */
export function useSubjectUnits(subjectId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.subjects.units(subjectId!),
    queryFn: () => subjectService.getUnits(subjectId!),
    enabled: !!subjectId,
  })
}

// ============================================================================
// Mutation Hooks
// ============================================================================

/**
 * Create a new subject
 */
export function useCreateSubject() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (data: SubjectFormData) => subjectService.createSubject(data),
    onSuccess: (newSubject) => {
      // Invalidate subjects list to refetch
      invalidateKeys.allSubjects(queryClient)
      toast.success(`Materia "${newSubject.name}" creada exitosamente`)
    },
    onError: (error) => {
      handleMutationError(error, 'crear materia')
    },
  })
}

/**
 * Update an existing subject
 */
export function useUpdateSubject() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<SubjectFormData> }) =>
      subjectService.updateSubject(id, data),
    onSuccess: (updatedSubject) => {
      // Update the subject in cache
      queryClient.setQueryData(
        queryKeys.subjects.detail(updatedSubject.id),
        updatedSubject
      )
      // Invalidate list to reflect changes
      invalidateKeys.allSubjects(queryClient)
      toast.success(`Materia "${updatedSubject.name}" actualizada`)
    },
    onError: (error) => {
      handleMutationError(error, 'actualizar materia')
    },
  })
}

/**
 * Delete a subject
 */
export function useDeleteSubject() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (id: string) => subjectService.deleteSubject(id),
    onSuccess: (_, deletedId) => {
      // Remove from cache
      queryClient.removeQueries({ queryKey: queryKeys.subjects.detail(deletedId) })
      // Invalidate list
      invalidateKeys.allSubjects(queryClient)
      toast.success('Materia eliminada exitosamente')
    },
    onError: (error) => {
      handleMutationError(error, 'eliminar materia')
    },
  })
}

/**
 * Update subject's master prompt
 */
export function useUpdateMasterPrompt() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ id, masterPrompt }: { id: string; masterPrompt: string }) =>
      subjectService.updateMasterPrompt(id, masterPrompt),
    onSuccess: (updatedSubject) => {
      // Update the subject in cache
      queryClient.setQueryData(
        queryKeys.subjects.detail(updatedSubject.id),
        updatedSubject
      )
      toast.success('Prompt maestro actualizado')
    },
    onError: (error) => {
      handleMutationError(error, 'actualizar prompt maestro')
    },
  })
}

/**
 * Reorder units within a subject
 */
export function useReorderUnits() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ subjectId, unitIds }: { subjectId: string; unitIds: string[] }) =>
      subjectService.reorderUnits(subjectId, unitIds),
    onSuccess: (updatedUnits, { subjectId }) => {
      // Update units in cache
      queryClient.setQueryData(queryKeys.subjects.units(subjectId), updatedUnits)
      toast.success('Orden de unidades actualizado')
    },
    onError: (error) => {
      handleMutationError(error, 'reordenar unidades')
    },
  })
}

/**
 * Create a new unit for a subject
 */
export function useCreateUnit() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ subjectId, data }: { subjectId: string; data: UnitFormData }) =>
      subjectService.createUnit(subjectId, data),
    onSuccess: (newUnit, { subjectId }) => {
      // Invalidate units list to refetch
      queryClient.invalidateQueries({ queryKey: queryKeys.subjects.units(subjectId) })
      // Also invalidate subject detail as it may include units
      queryClient.invalidateQueries({ queryKey: queryKeys.subjects.detail(subjectId) })
      toast.success(`Unidad "${newUnit.title}" creada exitosamente`)
    },
    onError: (error) => {
      handleMutationError(error, 'crear unidad')
    },
  })
}

/**
 * Update an existing unit
 */
export function useUpdateUnit() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      subjectId,
      unitId,
      data,
    }: {
      subjectId: string
      unitId: string
      data: Partial<UnitFormData>
    }) => subjectService.updateUnit(subjectId, unitId, data),
    onSuccess: (updatedUnit, { subjectId }) => {
      // Invalidate units list
      queryClient.invalidateQueries({ queryKey: queryKeys.subjects.units(subjectId) })
      // Also invalidate subject detail
      queryClient.invalidateQueries({ queryKey: queryKeys.subjects.detail(subjectId) })
      toast.success(`Unidad "${updatedUnit.title}" actualizada`)
    },
    onError: (error) => {
      handleMutationError(error, 'actualizar unidad')
    },
  })
}

/**
 * Delete a unit
 */
export function useDeleteUnit() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ subjectId, unitId }: { subjectId: string; unitId: string }) =>
      subjectService.deleteUnit(subjectId, unitId),
    onSuccess: (_, { subjectId }) => {
      // Invalidate units list
      queryClient.invalidateQueries({ queryKey: queryKeys.subjects.units(subjectId) })
      // Also invalidate subject detail
      queryClient.invalidateQueries({ queryKey: queryKeys.subjects.detail(subjectId) })
      toast.success('Unidad eliminada exitosamente')
    },
    onError: (error) => {
      handleMutationError(error, 'eliminar unidad')
    },
  })
}

/**
 * Bulk create or update units for a subject
 * Creates units that don't exist and updates existing ones
 */
export function useBulkSaveUnits() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: async ({
      subjectId,
      units,
    }: {
      subjectId: string
      units: Array<{ id?: string; title: string; number?: number; description?: string }>
    }) => {
      const results: Unit[] = []
      for (const unit of units) {
        if (unit.id) {
          // Update existing unit - backend only accepts title, description, learning_context
          const updated = await subjectService.updateUnit(subjectId, unit.id, {
            title: unit.title,
            description: unit.description,
          })
          results.push(updated)
        } else {
          // Create new unit
          const created = await subjectService.createUnit(subjectId, {
            title: unit.title,
            description: unit.description,
          })
          results.push(created)
        }
      }
      return results
    },
    onSuccess: (_, { subjectId }) => {
      // Invalidate units list
      queryClient.invalidateQueries({ queryKey: queryKeys.subjects.units(subjectId) })
      // Also invalidate subject detail
      queryClient.invalidateQueries({ queryKey: queryKeys.subjects.detail(subjectId) })
      toast.success('Unidades guardadas exitosamente')
    },
    onError: (error) => {
      handleMutationError(error, 'guardar unidades')
    },
  })
}

// ============================================================================
// Prefetch Helpers
// ============================================================================

/**
 * Prefetch a subject (useful for hover/link prefetching)
 */
export function usePrefetchSubject() {
  const queryClient = useQueryClient()

  return (id: string) => {
    queryClient.prefetchQuery({
      queryKey: queryKeys.subjects.detail(id),
      queryFn: () => subjectService.getSubject(id),
      staleTime: 5 * 60 * 1000, // 5 minutes
    })
  }
}

/**
 * Prefetch subject units
 */
export function usePrefetchSubjectUnits() {
  const queryClient = useQueryClient()

  return (subjectId: string) => {
    queryClient.prefetchQuery({
      queryKey: queryKeys.subjects.units(subjectId),
      queryFn: () => subjectService.getUnits(subjectId),
      staleTime: 5 * 60 * 1000,
    })
  }
}

// ============================================================================
// Optimistic Update Helpers
// ============================================================================

/**
 * Update subject in cache optimistically
 */
export function useOptimisticSubjectUpdate() {
  const queryClient = useQueryClient()

  return {
    /**
     * Set subject data optimistically before mutation
     */
    setOptimistic: (id: string, updater: (old: Subject | undefined) => Subject) => {
      const previousData = queryClient.getQueryData<Subject>(
        queryKeys.subjects.detail(id)
      )

      if (previousData) {
        queryClient.setQueryData(queryKeys.subjects.detail(id), updater(previousData))
      }

      return previousData
    },

    /**
     * Rollback to previous data on error
     */
    rollback: (id: string, previousData: Subject | undefined) => {
      if (previousData) {
        queryClient.setQueryData(queryKeys.subjects.detail(id), previousData)
      }
    },
  }
}
