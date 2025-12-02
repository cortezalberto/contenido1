/**
 * Generator Service - API client for criterios2 entities
 * Handles unit profiles, prompt templates, video scripts, and generation history
 */

import { api } from './api'
import type {
  UnitProfile,
  UnitProfileFormData,
  PromptTemplate,
  PromptTemplateFormData,
  VideoScript,
  VideoScriptConfig,
  GenerationHistoryEntry,
  ArtifactType,
  LLMGenerationResponse,
  TheoryGenerationRequest,
  ExercisesGenerationRequest,
  MCQGenerationRequest,
  VideoScriptGenerationRequest,
  UnitArtifacts,
} from '@/types'

// ============================================================================
// Unit Profile Endpoints
// ============================================================================

export const unitProfileService = {
  /**
   * Get unit profile
   */
  async getProfile(unitId: string): Promise<UnitProfile> {
    const { data } = await api.get<UnitProfile>(`/units/${unitId}/profile`)
    return data
  },

  /**
   * Create or update unit profile
   */
  async upsertProfile(unitId: string, profileData: UnitProfileFormData): Promise<UnitProfile> {
    const { data } = await api.put<UnitProfile>(`/units/${unitId}/profile`, profileData)
    return data
  },

  /**
   * Partially update unit profile
   */
  async patchProfile(unitId: string, profileData: Partial<UnitProfileFormData>): Promise<UnitProfile> {
    const { data } = await api.patch<UnitProfile>(`/units/${unitId}/profile`, profileData)
    return data
  },

  /**
   * Delete unit profile
   */
  async deleteProfile(unitId: string): Promise<void> {
    await api.delete(`/units/${unitId}/profile`)
  },
}

// ============================================================================
// Prompt Template Endpoints
// ============================================================================

export interface PromptTemplateFilters {
  subject_id?: string
  career_id?: string
  include_global?: boolean
}

export const promptTemplateService = {
  /**
   * List prompt templates with optional filtering
   */
  async listTemplates(filters?: PromptTemplateFilters): Promise<PromptTemplate[]> {
    const params = new URLSearchParams()
    if (filters?.subject_id) params.append('subject_id', filters.subject_id)
    if (filters?.career_id) params.append('career_id', filters.career_id)
    if (filters?.include_global !== undefined) {
      params.append('include_global', String(filters.include_global))
    }

    const { data } = await api.get<PromptTemplate[]>(`/prompt-templates?${params.toString()}`)
    return data
  },

  /**
   * List global templates only
   */
  async listGlobalTemplates(): Promise<PromptTemplate[]> {
    const { data } = await api.get<PromptTemplate[]>('/prompt-templates/global')
    return data
  },

  /**
   * Get a single template by ID
   */
  async getTemplate(templateId: string): Promise<PromptTemplate> {
    const { data } = await api.get<PromptTemplate>(`/prompt-templates/${templateId}`)
    return data
  },

  /**
   * Create a new template
   */
  async createTemplate(templateData: PromptTemplateFormData): Promise<PromptTemplate> {
    const { data } = await api.post<PromptTemplate>('/prompt-templates', templateData)
    return data
  },

  /**
   * Update a template
   */
  async updateTemplate(
    templateId: string,
    templateData: Partial<PromptTemplateFormData>
  ): Promise<PromptTemplate> {
    const { data } = await api.put<PromptTemplate>(
      `/prompt-templates/${templateId}`,
      templateData
    )
    return data
  },

  /**
   * Delete a template
   */
  async deleteTemplate(templateId: string): Promise<void> {
    await api.delete(`/prompt-templates/${templateId}`)
  },
}

// ============================================================================
// Video Script Endpoints
// ============================================================================

export const videoScriptService = {
  /**
   * Get video script for a unit
   */
  async getScript(unitId: string): Promise<VideoScript> {
    const { data } = await api.get<VideoScript>(`/units/${unitId}/video-script`)
    return data
  },

  /**
   * Create or update video script
   */
  async upsertScript(
    unitId: string,
    scriptData: VideoScriptConfig & { script_content: string }
  ): Promise<VideoScript> {
    const { data } = await api.put<VideoScript>(`/units/${unitId}/video-script`, scriptData)
    return data
  },

  /**
   * Partially update video script
   */
  async patchScript(
    unitId: string,
    scriptData: Partial<VideoScriptConfig & { script_content: string }>
  ): Promise<VideoScript> {
    const { data } = await api.patch<VideoScript>(`/units/${unitId}/video-script`, scriptData)
    return data
  },

  /**
   * Delete video script
   */
  async deleteScript(unitId: string): Promise<void> {
    await api.delete(`/units/${unitId}/video-script`)
  },
}

// ============================================================================
// Generation History Endpoints
// ============================================================================

export const generationHistoryService = {
  /**
   * Get generation history for a unit
   */
  async getHistory(unitId: string, artifactType?: ArtifactType): Promise<GenerationHistoryEntry[]> {
    const params = artifactType ? `?artifact_type=${artifactType}` : ''
    const { data } = await api.get<GenerationHistoryEntry[]>(`/units/${unitId}/history${params}`)
    return data
  },

  /**
   * Get official version of an artifact
   */
  async getOfficialVersion(
    unitId: string,
    artifactType: ArtifactType
  ): Promise<GenerationHistoryEntry> {
    const { data } = await api.get<GenerationHistoryEntry>(
      `/units/${unitId}/history/${artifactType}/official`
    )
    return data
  },

  /**
   * Get a single history entry
   */
  async getEntry(historyId: string): Promise<GenerationHistoryEntry> {
    const { data } = await api.get<GenerationHistoryEntry>(`/history/${historyId}`)
    return data
  },

  /**
   * Create a history entry (usually done automatically by generation)
   */
  async createEntry(
    unitId: string,
    entryData: {
      artifact_type: ArtifactType
      content_snapshot: Record<string, unknown>
      llm_provider: string
      llm_model: string
      parameters_used: Record<string, unknown>
      prompt_used?: string
    }
  ): Promise<GenerationHistoryEntry> {
    const { data } = await api.post<GenerationHistoryEntry>(
      `/units/${unitId}/history`,
      entryData
    )
    return data
  },

  /**
   * Mark a history entry as official
   */
  async markAsOfficial(historyId: string): Promise<GenerationHistoryEntry> {
    const { data } = await api.post<GenerationHistoryEntry>(
      `/history/${historyId}/mark-official`
    )
    return data
  },

  /**
   * Delete a history entry
   */
  async deleteEntry(historyId: string): Promise<void> {
    await api.delete(`/history/${historyId}`)
  },
}

// ============================================================================
// Content Generation Endpoints (LLM Generation)
// Types imported from @/types:
// - TheoryGenerationRequest
// - ExercisesGenerationRequest
// - MCQGenerationRequest
// - VideoScriptGenerationRequest
// - UnitArtifacts
// ============================================================================

export const contentGenerationService = {
  /**
   * Generate theory content for a unit
   */
  async generateTheory(
    unitId: string,
    request: TheoryGenerationRequest = {}
  ): Promise<LLMGenerationResponse> {
    const { data } = await api.post<LLMGenerationResponse>(
      `/units/${unitId}/generate/theory`,
      request
    )
    return data
  },

  /**
   * Generate exercises for a unit
   */
  async generateExercises(
    unitId: string,
    request: ExercisesGenerationRequest = {}
  ): Promise<LLMGenerationResponse> {
    const { data } = await api.post<LLMGenerationResponse>(
      `/units/${unitId}/generate/exercises`,
      request
    )
    return data
  },

  /**
   * Generate multiple choice questions for a unit
   */
  async generateMCQ(
    unitId: string,
    request: MCQGenerationRequest = {}
  ): Promise<LLMGenerationResponse> {
    const { data } = await api.post<LLMGenerationResponse>(
      `/units/${unitId}/generate/mcq`,
      request
    )
    return data
  },

  /**
   * Generate video script for a unit
   */
  async generateVideoScript(
    unitId: string,
    request: VideoScriptGenerationRequest = {}
  ): Promise<LLMGenerationResponse> {
    const { data } = await api.post<LLMGenerationResponse>(
      `/units/${unitId}/generate/video-script`,
      request
    )
    return data
  },

  /**
   * Get all artifacts for a unit
   */
  async getUnitArtifacts(unitId: string): Promise<UnitArtifacts> {
    const { data } = await api.get<UnitArtifacts>(`/units/${unitId}/artifacts`)
    return data
  },
}

// ============================================================================
// Export all services
// ============================================================================

export const generatorService = {
  unitProfile: unitProfileService,
  promptTemplate: promptTemplateService,
  videoScript: videoScriptService,
  generationHistory: generationHistoryService,
  contentGeneration: contentGenerationService,
}

export default generatorService