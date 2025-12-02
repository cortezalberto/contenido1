/**
 * Custom Hooks Index
 * Central export point for all custom hooks
 */

// Authentication
export { useAuth } from './useAuth'

// Data Fetching - Subjects
export {
  useSubjects,
  useSubject,
  useSubjectUnits,
  useCreateSubject,
  useUpdateSubject,
  useDeleteSubject,
  useUpdateMasterPrompt,
  useReorderUnits,
  usePrefetchSubject,
  usePrefetchSubjectUnits,
  useOptimisticSubjectUpdate,
  // Unit CRUD
  useCreateUnit,
  useUpdateUnit,
  useDeleteUnit,
  useBulkSaveUnits,
  type SubjectsQueryParams,
} from './useSubjects'

// Data Fetching - Academic Hierarchy
export {
  useUniversities,
  useUniversity,
  useCreateUniversity,
  useUpdateUniversity,
  useDeleteUniversity,
  useFaculties,
  useFaculty,
  useCreateFaculty,
  useUpdateFaculty,
  useDeleteFaculty,
  useCareers,
  useAllCareers,
  useCareer,
  useCreateCareer,
  useUpdateCareer,
  useDeleteCareer,
  useAcademicHierarchy,
  useAcademicCascade,
  type UniversitiesQueryParams,
  type CareersQueryParams,
} from './useAcademic'

// Data Fetching - Content, Questions, Exercises & Workflows
export {
  useUnitContent,
  useGenerateContent,
  useRegenerateContent,
  useRegeneratePdf,
  useGenerateAllContent,
  useUnitQuestions,
  useGenerateQuestions,
  useRegenerateGift,
  useGenerateAllQuestions,
  useUnitExercises,
  useGenerateExercises,
  useGenerateAllExercises,
  useWorkflows,
  useWorkflow,
  useWorkflowStatus,
  useRetryWorkflow,
  useCancelWorkflow,
  useUnitContentAndQuestions,
  type WorkflowsQueryParams,
} from './useContent'

// Pagination
export {
  usePagination,
  getPaginationRange,
  formatPaginationText,
  type PaginationState,
  type PaginationMeta,
  type UsePaginationOptions,
  type UsePaginationReturn,
} from './usePagination'

// Generator - Unit Profiles, Templates, Video Scripts, History (criterios2)
export {
  // Unit Profile
  useUnitProfile,
  useUpsertUnitProfile,
  usePatchUnitProfile,
  useDeleteUnitProfile,
  // Prompt Templates
  usePromptTemplates,
  useGlobalPromptTemplates,
  usePromptTemplate,
  useCreatePromptTemplate,
  useUpdatePromptTemplate,
  useDeletePromptTemplate,
  // Video Scripts
  useVideoScript,
  useUpsertVideoScript,
  useDeleteVideoScript,
  // Generation History
  useGenerationHistory,
  useOfficialVersion,
  useHistoryEntry,
  useCreateHistoryEntry,
  useMarkAsOfficial,
  useDeleteHistoryEntry,
  // Content Generation (LLM)
  useUnitArtifacts,
  useGenerateTheory,
  useGenerateMCQ,
  useGenerateVideoScript,
} from './useGenerator'

// Re-export useGenerateExercises from useGenerator with alias to avoid conflict
export { useGenerateExercises as useGenerateExercisesLLM } from './useGenerator'