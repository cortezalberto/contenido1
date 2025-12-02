import api from './api'
import type {
  Content,
  QuestionBank,
  QuestionGenerationConfig,
  ExerciseBank,
  ExerciseGenerationConfig,
  Workflow,
  MessageResponse,
  WorkflowGenerationResponse,
  BulkWorkflowGenerationResponse,
} from '@/types'

export const contentService = {
  // Content Generation - Single Unit (via n8n workflow)
  async generateContent(
    unitId: string,
    additionalContext?: string
  ): Promise<WorkflowGenerationResponse> {
    const response = await api.post<WorkflowGenerationResponse>(
      `/content/units/${unitId}/generate`,
      { additional_context: additionalContext }
    )
    return response.data
  },

  // Content Generation - All Units in Subject (via n8n workflow)
  async generateAllContent(subjectId: string): Promise<BulkWorkflowGenerationResponse> {
    const response = await api.post<BulkWorkflowGenerationResponse>(
      `/content/subjects/${subjectId}/generate`
    )
    return response.data
  },

  async getContent(unitId: string): Promise<Content> {
    const response = await api.get<Content>(`/content/units/${unitId}`)
    return response.data
  },

  async updateContent(unitId: string, data: Partial<Content>): Promise<Content> {
    const response = await api.put<Content>(`/content/units/${unitId}`, data)
    return response.data
  },

  async regenerateContent(unitId: string, customPrompt?: string): Promise<WorkflowGenerationResponse> {
    const response = await api.post<WorkflowGenerationResponse>(
      `/content/units/${unitId}/regenerate`,
      { custom_prompt: customPrompt }
    )
    return response.data
  },

  async regeneratePdf(contentId: string): Promise<WorkflowGenerationResponse> {
    const response = await api.post<WorkflowGenerationResponse>(
      `/content/${contentId}/regenerate-pdf`
    )
    return response.data
  },

  // Question Generation (Moodle format) - via n8n workflow
  async generateQuestions(
    unitId: string,
    config?: QuestionGenerationConfig
  ): Promise<WorkflowGenerationResponse> {
    const response = await api.post<WorkflowGenerationResponse>(
      `/questions/units/${unitId}/generate`,
      config
    )
    return response.data
  },

  async generateAllQuestions(
    subjectId: string,
    config?: QuestionGenerationConfig
  ): Promise<BulkWorkflowGenerationResponse> {
    const response = await api.post<BulkWorkflowGenerationResponse>(
      `/questions/generate-all/${subjectId}`,
      config
    )
    return response.data
  },

  async getQuestionBank(unitId: string): Promise<QuestionBank> {
    const response = await api.get<QuestionBank>(`/questions/units/${unitId}`)
    return response.data
  },

  async updateQuestion(
    unitId: string,
    questionIndex: number,
    data: Partial<QuestionBank['questions'][0]>
  ): Promise<QuestionBank['questions'][0]> {
    const response = await api.put(`/questions/units/${unitId}/questions/${questionIndex}`, data)
    return response.data
  },

  async deleteQuestion(unitId: string, questionIndex: number): Promise<void> {
    await api.delete(`/questions/units/${unitId}/questions/${questionIndex}`)
  },

  async addQuestion(
    unitId: string,
    question: Partial<QuestionBank['questions'][0]>
  ): Promise<QuestionBank['questions'][0]> {
    const response = await api.post(`/questions/units/${unitId}/questions`, question)
    return response.data
  },

  async regenerateGift(questionBankId: string): Promise<WorkflowGenerationResponse> {
    const response = await api.post<WorkflowGenerationResponse>(
      `/questions/${questionBankId}/regenerate-gift`
    )
    return response.data
  },

  // Exercise Generation - via n8n workflow
  async generateExercises(
    unitId: string,
    config?: ExerciseGenerationConfig
  ): Promise<WorkflowGenerationResponse> {
    const response = await api.post<WorkflowGenerationResponse>(
      `/exercises/units/${unitId}/generate`,
      config
    )
    return response.data
  },

  async generateAllExercises(
    subjectId: string,
    config?: ExerciseGenerationConfig
  ): Promise<BulkWorkflowGenerationResponse> {
    const response = await api.post<BulkWorkflowGenerationResponse>(
      `/exercises/generate-all/${subjectId}`,
      config
    )
    return response.data
  },

  async getExerciseBank(unitId: string): Promise<ExerciseBank> {
    const response = await api.get<ExerciseBank>(`/exercises/units/${unitId}`)
    return response.data
  },

  async updateExercise(
    unitId: string,
    exerciseIndex: number,
    data: Partial<ExerciseBank['exercises'][0]>
  ): Promise<ExerciseBank['exercises'][0]> {
    const response = await api.put(`/exercises/units/${unitId}/exercises/${exerciseIndex}`, data)
    return response.data
  },

  async deleteExercise(unitId: string, exerciseIndex: number): Promise<void> {
    await api.delete(`/exercises/units/${unitId}/exercises/${exerciseIndex}`)
  },

  async addExercise(
    unitId: string,
    exercise: Partial<ExerciseBank['exercises'][0]>
  ): Promise<ExerciseBank['exercises'][0]> {
    const response = await api.post(`/exercises/units/${unitId}/exercises`, exercise)
    return response.data
  },
}

export const workflowService = {
  async getWorkflows(params?: {
    page?: number
    size?: number
    status?: string
    type?: string
    subject_id?: string
  }): Promise<{ items: Workflow[]; total: number; page: number; pages: number }> {
    const response = await api.get('/workflows', { params })
    return response.data
  },

  async getWorkflow(id: string): Promise<Workflow> {
    const response = await api.get<Workflow>(`/workflows/${id}`)
    return response.data
  },

  async retryWorkflow(id: string): Promise<Workflow> {
    const response = await api.post<Workflow>(`/workflows/${id}/retry`)
    return response.data
  },

  async cancelWorkflow(id: string): Promise<MessageResponse> {
    const response = await api.post<MessageResponse>(`/workflows/${id}/cancel`)
    return response.data
  },
}