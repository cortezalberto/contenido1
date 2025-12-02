import api from './api'
import type {
  Subject,
  SubjectFormData,
  Unit,
  UnitFormData,
  PaginatedResponse,
  MessageResponse,
} from '@/types'

// Helper to map backend 'number' to frontend 'order' for backwards compatibility
const mapUnitResponse = (unit: Unit): Unit => ({
  ...unit,
  order: unit.number, // Alias for backwards compatibility
})

export const subjectService = {
  // Subjects
  async getSubjects(params?: {
    page?: number
    size?: number
    status?: string
    career_id?: string
  }): Promise<PaginatedResponse<Subject>> {
    const response = await api.get<PaginatedResponse<Subject>>('/subjects', { params })
    return response.data
  },

  async getSubject(id: string): Promise<Subject> {
    const response = await api.get<Subject>(`/subjects/${id}`)
    return response.data
  },

  async createSubject(data: SubjectFormData): Promise<Subject> {
    const response = await api.post<Subject>('/subjects', data)
    return response.data
  },

  async updateSubject(id: string, data: Partial<SubjectFormData>): Promise<Subject> {
    const response = await api.put<Subject>(`/subjects/${id}`, data)
    return response.data
  },

  async deleteSubject(id: string): Promise<MessageResponse> {
    const response = await api.delete<MessageResponse>(`/subjects/${id}`)
    return response.data
  },

  async updateMasterPrompt(id: string, masterPrompt: string): Promise<Subject> {
    const response = await api.patch<Subject>(`/subjects/${id}/master-prompt`, {
      master_prompt: masterPrompt,
    })
    return response.data
  },

  // Units
  async getUnits(subjectId: string): Promise<Unit[]> {
    const response = await api.get<Unit[]>(`/subjects/${subjectId}/units`)
    return response.data.map(mapUnitResponse)
  },

  async getUnit(subjectId: string, unitId: string): Promise<Unit> {
    const response = await api.get<Unit>(`/subjects/${subjectId}/units/${unitId}`)
    return mapUnitResponse(response.data)
  },

  async createUnit(subjectId: string, data: UnitFormData): Promise<Unit> {
    const response = await api.post<Unit>(`/subjects/${subjectId}/units`, data)
    return mapUnitResponse(response.data)
  },

  async updateUnit(_subjectId: string, unitId: string, data: Partial<UnitFormData>): Promise<Unit> {
    // Backend uses /units/{unit_id} directly
    const response = await api.put<Unit>(`/units/${unitId}`, data)
    return mapUnitResponse(response.data)
  },

  async deleteUnit(subjectId: string, unitId: string): Promise<MessageResponse> {
    const response = await api.delete<MessageResponse>(`/subjects/${subjectId}/units/${unitId}`)
    return response.data
  },

  async reorderUnits(subjectId: string, unitIds: string[]): Promise<Unit[]> {
    const response = await api.post<Unit[]>(`/subjects/${subjectId}/units/reorder`, {
      unit_ids: unitIds,
    })
    return response.data.map(mapUnitResponse)
  },
}