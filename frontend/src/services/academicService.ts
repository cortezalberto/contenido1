import api from './api'
import type { University, Faculty, Career, PaginatedResponse } from '@/types'

export interface UniversityFormData {
  name: string
  code: string
}

export interface FacultyFormData {
  name: string
  code: string
}

export interface CareerFormData {
  name: string
  code: string
  duration_years?: number
  description?: string
}

export const academicService = {
  // ============================================================================
  // Universities
  // ============================================================================
  async getUniversities(params?: {
    page?: number
    size?: number
    is_active?: boolean
  }): Promise<PaginatedResponse<University>> {
    const response = await api.get<PaginatedResponse<University>>('/universities', { params })
    return response.data
  },

  async getUniversity(id: string): Promise<University> {
    const response = await api.get<University>(`/universities/${id}`)
    return response.data
  },

  async createUniversity(data: UniversityFormData): Promise<University> {
    const response = await api.post<University>('/universities', data)
    return response.data
  },

  async updateUniversity(id: string, data: Partial<UniversityFormData>): Promise<University> {
    const response = await api.put<University>(`/universities/${id}`, data)
    return response.data
  },

  async deleteUniversity(id: string): Promise<void> {
    await api.delete(`/universities/${id}`)
  },

  // ============================================================================
  // Faculties (nested under universities)
  // ============================================================================
  async getFaculties(universityId: string): Promise<Faculty[]> {
    const response = await api.get<Faculty[]>(`/universities/${universityId}/faculties`)
    return response.data
  },

  async getFaculty(universityId: string, facultyId: string): Promise<Faculty> {
    const response = await api.get<Faculty>(`/universities/${universityId}/faculties/${facultyId}`)
    return response.data
  },

  async createFaculty(universityId: string, data: FacultyFormData): Promise<Faculty> {
    const response = await api.post<Faculty>(`/universities/${universityId}/faculties`, data)
    return response.data
  },

  async updateFaculty(universityId: string, facultyId: string, data: Partial<FacultyFormData>): Promise<Faculty> {
    const response = await api.put<Faculty>(`/universities/${universityId}/faculties/${facultyId}`, data)
    return response.data
  },

  async deleteFaculty(universityId: string, facultyId: string): Promise<void> {
    await api.delete(`/universities/${universityId}/faculties/${facultyId}`)
  },

  // ============================================================================
  // Careers (nested under universities/faculties)
  // ============================================================================
  async getCareers(universityId: string, facultyId: string): Promise<Career[]> {
    const response = await api.get<Career[]>(
      `/universities/${universityId}/faculties/${facultyId}/careers`
    )
    return response.data
  },

  async getCareer(universityId: string, facultyId: string, careerId: string): Promise<Career> {
    const response = await api.get<Career>(
      `/universities/${universityId}/faculties/${facultyId}/careers/${careerId}`
    )
    return response.data
  },

  async createCareer(universityId: string, facultyId: string, data: CareerFormData): Promise<Career> {
    const response = await api.post<Career>(
      `/universities/${universityId}/faculties/${facultyId}/careers`,
      data
    )
    return response.data
  },

  async updateCareer(
    universityId: string,
    facultyId: string,
    careerId: string,
    data: Partial<CareerFormData>
  ): Promise<Career> {
    const response = await api.put<Career>(
      `/universities/${universityId}/faculties/${facultyId}/careers/${careerId}`,
      data
    )
    return response.data
  },

  async deleteCareer(universityId: string, facultyId: string, careerId: string): Promise<void> {
    await api.delete(`/universities/${universityId}/faculties/${facultyId}/careers/${careerId}`)
  },

  // Get all careers (for dropdowns)
  async getAllCareers(params?: {
    page?: number
    size?: number
    is_active?: boolean
  }): Promise<PaginatedResponse<Career>> {
    const response = await api.get<PaginatedResponse<Career>>('/careers', { params })
    return response.data
  },

  // ============================================================================
  // Hierarchy
  // ============================================================================
  async getAcademicHierarchy(universityId: string): Promise<{
    university: University
    faculties: (Faculty & { careers: Career[] })[]
  }> {
    const university = await this.getUniversity(universityId)
    const faculties = await this.getFaculties(universityId)

    const facultiesWithCareers = await Promise.all(
      faculties.map(async (faculty) => {
        const careers = await this.getCareers(universityId, faculty.id)
        return { ...faculty, careers }
      })
    )

    return {
      university,
      faculties: facultiesWithCareers,
    }
  },
}
