/**
 * React Query Configuration
 * Centralized query client with default options
 */

import { QueryClient, QueryCache, MutationCache } from '@tanstack/react-query'
import { isAuthError } from './error-handler'

/**
 * Create and configure the QueryClient instance
 *
 * NOTE: Global error handlers are intentionally NOT configured here.
 * Each hook handles its own errors via onError callbacks to:
 * 1. Avoid duplicate toast notifications
 * 2. Allow custom error messages per operation
 * 3. Provide better control over error UX
 */
export function createQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        // Stale time: 5 minutes (data considered fresh)
        staleTime: 5 * 60 * 1000,
        // Cache time: 30 minutes (keep in cache)
        gcTime: 30 * 60 * 1000,
        // Retry configuration
        retry: (failureCount, error) => {
          // Don't retry on auth errors
          if (isAuthError(error)) return false
          // Retry up to 2 times for other errors
          return failureCount < 2
        },
        retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
        // Refetch configuration
        refetchOnWindowFocus: false,
        refetchOnReconnect: true,
      },
      mutations: {
        // Retry mutations once on failure (except auth errors)
        retry: (failureCount, error) => {
          if (isAuthError(error)) return false
          return failureCount < 1
        },
      },
    },
    // Query cache without global error handler (errors handled in individual hooks)
    queryCache: new QueryCache({
      onError: (error, query) => {
        // Only log errors for debugging, don't show toasts
        // Individual query hooks handle their own error display
        console.error('[QueryCache] Query error:', {
          queryKey: query.queryKey,
          error,
        })
      },
    }),
    // Mutation cache without global error handler (errors handled in individual hooks)
    mutationCache: new MutationCache({
      onError: (error, _variables, _context, mutation) => {
        // Only log errors for debugging, don't show toasts
        // Individual mutation hooks handle their own error display
        console.error('[MutationCache] Mutation error:', {
          mutationKey: mutation.options.mutationKey,
          error,
        })
      },
    }),
  })
}

/**
 * Query key factory for consistent key management
 */
export const queryKeys = {
  // Auth
  auth: {
    all: ['auth'] as const,
    user: () => [...queryKeys.auth.all, 'user'] as const,
  },

  // Academic hierarchy
  universities: {
    all: ['universities'] as const,
    list: (filters?: object) =>
      [...queryKeys.universities.all, 'list', filters] as const,
    detail: (id: string) => [...queryKeys.universities.all, 'detail', id] as const,
    faculties: (id: string) => [...queryKeys.universities.all, id, 'faculties'] as const,
  },

  faculties: {
    all: ['faculties'] as const,
    list: (filters?: object) =>
      [...queryKeys.faculties.all, 'list', filters] as const,
    detail: (id: string) => [...queryKeys.faculties.all, 'detail', id] as const,
    careers: (id: string) => [...queryKeys.faculties.all, id, 'careers'] as const,
  },

  careers: {
    all: ['careers'] as const,
    list: (filters?: object) =>
      [...queryKeys.careers.all, 'list', filters] as const,
    detail: (id: string) => [...queryKeys.careers.all, 'detail', id] as const,
  },

  // Subjects
  subjects: {
    all: ['subjects'] as const,
    list: (filters?: object) =>
      [...queryKeys.subjects.all, 'list', filters] as const,
    detail: (id: string) => [...queryKeys.subjects.all, 'detail', id] as const,
    status: (id: string) => [...queryKeys.subjects.all, id, 'status'] as const,
    units: (id: string) => [...queryKeys.subjects.all, id, 'units'] as const,
  },

  // Units
  units: {
    all: ['units'] as const,
    detail: (id: string) => [...queryKeys.units.all, 'detail', id] as const,
    content: (id: string) => [...queryKeys.units.all, id, 'content'] as const,
    questions: (id: string) => [...queryKeys.units.all, id, 'questions'] as const,
    exercises: (id: string) => [...queryKeys.units.all, id, 'exercises'] as const,
    resources: (id: string) => [...queryKeys.units.all, id, 'resources'] as const,
    profile: (id: string) => [...queryKeys.units.all, id, 'profile'] as const,
    videoScript: (id: string) => [...queryKeys.units.all, id, 'video-script'] as const,
    history: (id: string, artifactType?: string) =>
      [...queryKeys.units.all, id, 'history', artifactType] as const,
    artifacts: (id: string) => [...queryKeys.units.all, id, 'artifacts'] as const,
  },

  // Prompt Templates (criterios2)
  promptTemplates: {
    all: ['prompt-templates'] as const,
    list: (filters?: object) =>
      [...queryKeys.promptTemplates.all, 'list', filters] as const,
    detail: (id: string) => [...queryKeys.promptTemplates.all, 'detail', id] as const,
    global: () => [...queryKeys.promptTemplates.all, 'global'] as const,
  },

  // Workflows
  workflows: {
    all: ['workflows'] as const,
    list: (filters?: object) =>
      [...queryKeys.workflows.all, 'list', filters] as const,
    detail: (id: string) => [...queryKeys.workflows.all, 'detail', id] as const,
    status: (id: string) => [...queryKeys.workflows.all, id, 'status'] as const,
  },
} as const

/**
 * Invalidation helpers
 */
export const invalidateKeys = {
  allSubjects: (queryClient: QueryClient) =>
    queryClient.invalidateQueries({ queryKey: queryKeys.subjects.all }),

  subjectDetail: (queryClient: QueryClient, id: string) =>
    queryClient.invalidateQueries({ queryKey: queryKeys.subjects.detail(id) }),

  subjectUnits: (queryClient: QueryClient, subjectId: string) =>
    queryClient.invalidateQueries({ queryKey: queryKeys.subjects.units(subjectId) }),

  unitContent: (queryClient: QueryClient, unitId: string) =>
    queryClient.invalidateQueries({ queryKey: queryKeys.units.content(unitId) }),

  unitQuestions: (queryClient: QueryClient, unitId: string) =>
    queryClient.invalidateQueries({ queryKey: queryKeys.units.questions(unitId) }),

  unitExercises: (queryClient: QueryClient, unitId: string) =>
    queryClient.invalidateQueries({ queryKey: queryKeys.units.exercises(unitId) }),

  allWorkflows: (queryClient: QueryClient) =>
    queryClient.invalidateQueries({ queryKey: queryKeys.workflows.all }),

  academicHierarchy: (queryClient: QueryClient) => {
    queryClient.invalidateQueries({ queryKey: queryKeys.universities.all })
    queryClient.invalidateQueries({ queryKey: queryKeys.faculties.all })
    queryClient.invalidateQueries({ queryKey: queryKeys.careers.all })
  },

  // Unit profile and generation (criterios2)
  unitProfile: (queryClient: QueryClient, unitId: string) =>
    queryClient.invalidateQueries({ queryKey: queryKeys.units.profile(unitId) }),

  unitVideoScript: (queryClient: QueryClient, unitId: string) =>
    queryClient.invalidateQueries({ queryKey: queryKeys.units.videoScript(unitId) }),

  unitHistory: (queryClient: QueryClient, unitId: string) =>
    queryClient.invalidateQueries({ queryKey: queryKeys.units.history(unitId) }),

  allPromptTemplates: (queryClient: QueryClient) =>
    queryClient.invalidateQueries({ queryKey: queryKeys.promptTemplates.all }),

  unitArtifacts: (queryClient: QueryClient, unitId: string) =>
    queryClient.invalidateQueries({ queryKey: queryKeys.units.artifacts(unitId) }),
}
