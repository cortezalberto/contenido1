/**
 * Faculty Detail Page
 * Shows faculty details and list of careers
 */

import { useParams, Link } from 'react-router-dom'
import {
  ArrowLeft,
  Edit,
  Plus,
  School,
  GraduationCap,
  MoreVertical,
  Loader2,
  AlertCircle,
  Trash2,
  Eye,
} from 'lucide-react'
import { useState } from 'react'
import { Button, Card, CardContent, CardHeader, CardTitle, Badge } from '@/components/ui'
import { useUniversity, useFaculty, useCareers, useDeleteCareer } from '@/hooks'
import type { Career } from '@/types'

// ============================================================================
// Career Card Component
// ============================================================================

interface CareerCardProps {
  career: Career
  universityId: string
  facultyId: string
  onDelete: (careerId: string) => void
  isDeleting: boolean
}

function CareerCard({ career, universityId, facultyId, onDelete, isDeleting }: CareerCardProps) {
  const [showMenu, setShowMenu] = useState(false)

  const handleDelete = () => {
    if (window.confirm(`¿Estas seguro de eliminar "${career.name}"?`)) {
      onDelete(career.id)
    }
    setShowMenu(false)
  }

  return (
    <div className="flex items-center gap-4 p-4 rounded-lg border border-gray-200 hover:border-gray-300 transition-colors">
      <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
        <GraduationCap className="h-5 w-5 text-primary-600" />
      </div>
      <div className="flex-1">
        <h4 className="font-medium text-gray-900">{career.name}</h4>
        <p className="text-sm text-gray-500">{career.code}</p>
      </div>
      <div className="flex items-center gap-2">
        <Badge>{career.duration_years} años</Badge>
        <div className="relative">
          <button
            className="p-2 rounded hover:bg-gray-100"
            onClick={() => setShowMenu(!showMenu)}
            onBlur={() => setTimeout(() => setShowMenu(false), 200)}
          >
            <MoreVertical className="h-4 w-4 text-gray-400" />
          </button>
          {showMenu && (
            <div className="absolute right-0 mt-1 w-40 bg-white rounded-lg shadow-lg border border-gray-200 py-1 z-10">
              <Link
                to={`/universities/${universityId}/faculties/${facultyId}/careers/${career.id}`}
                className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
              >
                <Eye className="h-4 w-4" />
                Ver detalle
              </Link>
              <Link
                to={`/universities/${universityId}/faculties/${facultyId}/careers/${career.id}/edit`}
                className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
              >
                <Edit className="h-4 w-4" />
                Editar
              </Link>
              <button
                onClick={handleDelete}
                disabled={isDeleting}
                className="flex items-center gap-2 w-full px-4 py-2 text-sm text-red-600 hover:bg-red-50 disabled:opacity-50"
              >
                <Trash2 className="h-4 w-4" />
                {isDeleting ? 'Eliminando...' : 'Eliminar'}
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

// ============================================================================
// Main Component
// ============================================================================

export function FacultyDetailPage() {
  const { universityId, facultyId } = useParams<{ universityId: string; facultyId: string }>()

  const {
    data: university,
    isLoading: isLoadingUniversity,
  } = useUniversity(universityId)

  const {
    data: faculty,
    isLoading: isLoadingFaculty,
    isError: isErrorFaculty,
    error: errorFaculty,
  } = useFaculty(universityId, facultyId)

  const {
    data: careers,
    isLoading: isLoadingCareers,
    isError: isErrorCareers,
    error: errorCareers,
  } = useCareers(universityId, facultyId)

  const deleteCareer = useDeleteCareer()

  const handleDeleteCareer = (careerId: string) => {
    deleteCareer.mutate({ universityId: universityId!, facultyId: facultyId!, careerId })
  }

  if (isLoadingUniversity || isLoadingFaculty || isLoadingCareers) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="h-8 w-8 animate-spin text-primary-600" />
      </div>
    )
  }

  if (isErrorFaculty) {
    return (
      <Card>
        <CardContent className="p-12 text-center">
          <AlertCircle className="h-12 w-12 mx-auto text-red-400 mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">Error al cargar</h3>
          <p className="text-gray-500 mb-4">
            {(errorFaculty as Error).message || 'No se pudo cargar la facultad'}
          </p>
          <Link to={`/universities/${universityId}`}>
            <Button variant="outline">Volver a universidad</Button>
          </Link>
        </CardContent>
      </Card>
    )
  }

  if (!faculty) {
    return (
      <Card>
        <CardContent className="p-12 text-center">
          <p className="text-gray-500 mb-4">Facultad no encontrada</p>
          <Link to={`/universities/${universityId}`}>
            <Button variant="outline">Volver a universidad</Button>
          </Link>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="space-y-6">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-sm text-gray-500">
        <Link to="/universities" className="hover:text-gray-700">
          Universidades
        </Link>
        <span>/</span>
        <Link to={`/universities/${universityId}`} className="hover:text-gray-700">
          {university?.name || 'Universidad'}
        </Link>
        <span>/</span>
        <span className="text-gray-900">{faculty.name}</span>
      </div>

      {/* Header */}
      <div className="flex items-center gap-4">
        <Link
          to={`/universities/${universityId}`}
          className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div className="flex-1">
          <div className="flex items-center gap-3">
            <School className="h-8 w-8 text-primary-600" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{faculty.name}</h1>
              <p className="text-gray-500 mt-1">{faculty.code}</p>
            </div>
            {faculty.is_active ? (
              <Badge variant="success">Activa</Badge>
            ) : (
              <Badge>Inactiva</Badge>
            )}
          </div>
        </div>
        <Link to={`/universities/${universityId}/faculties/${facultyId}/edit`}>
          <Button variant="outline">
            <Edit className="h-4 w-4 mr-2" />
            Editar
          </Button>
        </Link>
      </div>

      {/* University Info Card */}
      <Card>
        <CardHeader>
          <CardTitle>Universidad</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center">
              <School className="h-5 w-5 text-gray-600" />
            </div>
            <div>
              <p className="font-medium text-gray-900">{university?.name}</p>
              <p className="text-sm text-gray-500">{university?.code}</p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Careers Section */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Carreras ({careers?.length || 0})</CardTitle>
          <Link to={`/universities/${universityId}/faculties/${facultyId}/careers/new`}>
            <Button size="sm">
              <Plus className="h-4 w-4 mr-2" />
              Agregar Carrera
            </Button>
          </Link>
        </CardHeader>
        <CardContent>
          {isErrorCareers ? (
            <div className="text-center py-8">
              <AlertCircle className="h-8 w-8 mx-auto text-red-400 mb-2" />
              <p className="text-gray-500">
                {(errorCareers as Error).message || 'Error al cargar carreras'}
              </p>
            </div>
          ) : careers && careers.length > 0 ? (
            <div className="space-y-3">
              {careers.map((career) => (
                <CareerCard
                  key={career.id}
                  career={career}
                  universityId={universityId!}
                  facultyId={facultyId!}
                  onDelete={handleDeleteCareer}
                  isDeleting={
                    deleteCareer.isPending &&
                    deleteCareer.variables?.careerId === career.id
                  }
                />
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <GraduationCap className="h-12 w-12 mx-auto text-gray-300 mb-2" />
              <p className="text-gray-500 mb-4">No hay carreras registradas</p>
              <Link to={`/universities/${universityId}/faculties/${facultyId}/careers/new`}>
                <Button>
                  <Plus className="h-4 w-4 mr-2" />
                  Crear Primera Carrera
                </Button>
              </Link>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Statistics */}
      <Card>
        <CardHeader>
          <CardTitle>Estadisticas</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-500">Carreras</p>
              <p className="text-2xl font-bold text-gray-900">{careers?.length || 0}</p>
            </div>
            <div className="p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-500">Materias</p>
              <p className="text-2xl font-bold text-gray-900">0</p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}