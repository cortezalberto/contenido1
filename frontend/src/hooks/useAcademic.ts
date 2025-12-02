/**
 * Academic Hierarchy Data Fetching Hooks
 * React Query hooks for universities, faculties, and careers
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { academicService } from '@/services/academicService'
import { queryKeys } from '@/lib/query-client'
import { handleMutationError } from '@/lib/error-handler'

// ============================================================================
// Query Parameter Types
// ============================================================================

export interface UniversitiesQueryParams {
  page?: number
  size?: number
  is_active?: boolean
}

export interface CareersQueryParams {
  page?: number
  size?: number
  is_active?: boolean
}

// ============================================================================
// Universities Hooks
// ============================================================================

/**
 * Fetch paginated list of universities
 */
export function useUniversities(params?: UniversitiesQueryParams) {
  return useQuery({
    queryKey: queryKeys.universities.list(params),
    queryFn: () => academicService.getUniversities(params),
  })
}

/**
 * Fetch a single university
 */
export function useUniversity(id: string | undefined) {
  return useQuery({
    queryKey: queryKeys.universities.detail(id!),
    queryFn: () => academicService.getUniversity(id!),
    enabled: !!id,
  })
}

/**
 * Create a new university
 */
export function useCreateUniversity() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (data: { name: string; code: string }) =>
      academicService.createUniversity(data),
    onSuccess: (newUniversity) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.universities.all })
      toast.success(`Universidad "${newUniversity.name}" creada`)
    },
    onError: (error) => {
      handleMutationError(error, 'crear universidad')
    },
  })
}

/**
 * Update a university
 */
export function useUpdateUniversity() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      id,
      data,
    }: {
      id: string
      data: Partial<{ name: string; code: string }>
    }) => academicService.updateUniversity(id, data),
    onSuccess: (updatedUniversity) => {
      queryClient.setQueryData(
        queryKeys.universities.detail(updatedUniversity.id),
        updatedUniversity
      )
      queryClient.invalidateQueries({ queryKey: queryKeys.universities.all })
      toast.success(`Universidad "${updatedUniversity.name}" actualizada`)
    },
    onError: (error) => {
      handleMutationError(error, 'actualizar universidad')
    },
  })
}

/**
 * Delete a university
 */
export function useDeleteUniversity() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (id: string) => academicService.deleteUniversity(id),
    onSuccess: (_, id) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.universities.all })
      queryClient.removeQueries({ queryKey: queryKeys.universities.detail(id) })
      toast.success('Universidad eliminada')
    },
    onError: (error) => {
      handleMutationError(error, 'eliminar universidad')
    },
  })
}

// ============================================================================
// Faculties Hooks
// ============================================================================

/**
 * Fetch faculties for a university
 */
export function useFaculties(universityId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.universities.faculties(universityId!),
    queryFn: () => academicService.getFaculties(universityId!),
    enabled: !!universityId,
  })
}

/**
 * Fetch a single faculty
 */
export function useFaculty(universityId: string | undefined, facultyId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.faculties.detail(facultyId!),
    queryFn: () => academicService.getFaculty(universityId!, facultyId!),
    enabled: !!universityId && !!facultyId,
  })
}

/**
 * Create a new faculty
 */
export function useCreateFaculty() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      universityId,
      data,
    }: {
      universityId: string
      data: { name: string; code: string }
    }) => academicService.createFaculty(universityId, data),
    onSuccess: (newFaculty, { universityId }) => {
      queryClient.invalidateQueries({
        queryKey: queryKeys.universities.faculties(universityId),
      })
      toast.success(`Facultad "${newFaculty.name}" creada`)
    },
    onError: (error) => {
      handleMutationError(error, 'crear facultad')
    },
  })
}

/**
 * Update a faculty
 */
export function useUpdateFaculty() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      universityId,
      facultyId,
      data,
    }: {
      universityId: string
      facultyId: string
      data: Partial<{ name: string; code: string }>
    }) => academicService.updateFaculty(universityId, facultyId, data),
    onSuccess: (updatedFaculty, { universityId, facultyId }) => {
      queryClient.setQueryData(queryKeys.faculties.detail(facultyId), updatedFaculty)
      queryClient.invalidateQueries({
        queryKey: queryKeys.universities.faculties(universityId),
      })
      toast.success(`Facultad "${updatedFaculty.name}" actualizada`)
    },
    onError: (error) => {
      handleMutationError(error, 'actualizar facultad')
    },
  })
}

/**
 * Delete a faculty
 */
export function useDeleteFaculty() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      universityId,
      facultyId,
    }: {
      universityId: string
      facultyId: string
    }) => academicService.deleteFaculty(universityId, facultyId),
    onSuccess: (_, { universityId, facultyId }) => {
      queryClient.invalidateQueries({
        queryKey: queryKeys.universities.faculties(universityId),
      })
      queryClient.removeQueries({ queryKey: queryKeys.faculties.detail(facultyId) })
      toast.success('Facultad eliminada')
    },
    onError: (error) => {
      handleMutationError(error, 'eliminar facultad')
    },
  })
}

// ============================================================================
// Careers Hooks (nested under universities/faculties)
// ============================================================================

/**
 * Fetch careers for a faculty (requires universityId for nested route)
 */
export function useCareers(universityId: string | undefined, facultyId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.faculties.careers(facultyId!),
    queryFn: () => academicService.getCareers(universityId!, facultyId!),
    enabled: !!universityId && !!facultyId,
  })
}

/**
 * Fetch all careers (paginated, for dropdowns)
 */
export function useAllCareers(params?: CareersQueryParams) {
  return useQuery({
    queryKey: queryKeys.careers.list(params),
    queryFn: () => academicService.getAllCareers(params),
  })
}

/**
 * Fetch a single career
 */
export function useCareer(
  universityId: string | undefined,
  facultyId: string | undefined,
  careerId: string | undefined
) {
  return useQuery({
    queryKey: queryKeys.careers.detail(careerId!),
    queryFn: () => academicService.getCareer(universityId!, facultyId!, careerId!),
    enabled: !!universityId && !!facultyId && !!careerId,
  })
}

/**
 * Create a new career
 */
export function useCreateCareer() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      universityId,
      facultyId,
      data,
    }: {
      universityId: string
      facultyId: string
      data: { name: string; code: string; duration_years?: number; description?: string }
    }) => academicService.createCareer(universityId, facultyId, data),
    onSuccess: (newCareer, { facultyId }) => {
      queryClient.invalidateQueries({
        queryKey: queryKeys.faculties.careers(facultyId),
      })
      queryClient.invalidateQueries({ queryKey: queryKeys.careers.all })
      toast.success(`Carrera "${newCareer.name}" creada`)
    },
    onError: (error) => {
      handleMutationError(error, 'crear carrera')
    },
  })
}

/**
 * Update a career
 */
export function useUpdateCareer() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      universityId,
      facultyId,
      careerId,
      data,
    }: {
      universityId: string
      facultyId: string
      careerId: string
      data: Partial<{ name: string; code: string; duration_years?: number; description?: string }>
    }) => academicService.updateCareer(universityId, facultyId, careerId, data),
    onSuccess: (updatedCareer, { facultyId, careerId }) => {
      queryClient.setQueryData(queryKeys.careers.detail(careerId), updatedCareer)
      queryClient.invalidateQueries({
        queryKey: queryKeys.faculties.careers(facultyId),
      })
      queryClient.invalidateQueries({ queryKey: queryKeys.careers.all })
      toast.success(`Carrera "${updatedCareer.name}" actualizada`)
    },
    onError: (error) => {
      handleMutationError(error, 'actualizar carrera')
    },
  })
}

/**
 * Delete a career
 */
export function useDeleteCareer() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({
      universityId,
      facultyId,
      careerId,
    }: {
      universityId: string
      facultyId: string
      careerId: string
    }) => academicService.deleteCareer(universityId, facultyId, careerId),
    onSuccess: (_, { facultyId, careerId }) => {
      queryClient.invalidateQueries({
        queryKey: queryKeys.faculties.careers(facultyId),
      })
      queryClient.invalidateQueries({ queryKey: queryKeys.careers.all })
      queryClient.removeQueries({ queryKey: queryKeys.careers.detail(careerId) })
      toast.success('Carrera eliminada')
    },
    onError: (error) => {
      handleMutationError(error, 'eliminar carrera')
    },
  })
}

// ============================================================================
// Combined Hooks
// ============================================================================

/**
 * Fetch full academic hierarchy for a university
 */
export function useAcademicHierarchy(universityId: string | undefined) {
  return useQuery({
    queryKey: [...queryKeys.universities.detail(universityId!), 'hierarchy'],
    queryFn: () => academicService.getAcademicHierarchy(universityId!),
    enabled: !!universityId,
    staleTime: 10 * 60 * 1000, // Cache for 10 minutes (hierarchy changes rarely)
  })
}

/**
 * Cascading select hook for academic hierarchy
 * Returns faculties and careers based on selected university/faculty
 */
export function useAcademicCascade(
  universityId: string | undefined,
  facultyId: string | undefined
) {
  const facultiesQuery = useFaculties(universityId)
  const careersQuery = useCareers(universityId, facultyId)

  return {
    faculties: {
      data: facultiesQuery.data ?? [],
      isLoading: facultiesQuery.isLoading,
      error: facultiesQuery.error,
    },
    careers: {
      data: careersQuery.data ?? [],
      isLoading: careersQuery.isLoading,
      error: careersQuery.error,
    },
    // Helper to check if we can load careers
    canLoadCareers: !!facultyId && !facultiesQuery.isLoading,
  }
}
