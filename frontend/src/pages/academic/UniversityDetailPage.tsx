/**
 * University Detail Page
 * Shows university details and list of faculties
 */

import { useParams, Link } from 'react-router-dom'
import {
  ArrowLeft,
  Edit,
  Plus,
  Building2,
  School,
  MoreVertical,
  Loader2,
  AlertCircle,
  Trash2,
  Eye,
} from 'lucide-react'
import { useState } from 'react'
import { Button, Card, CardContent, CardHeader, CardTitle, Badge } from '@/components/ui'
import { useUniversity, useFaculties, useDeleteFaculty } from '@/hooks'
import type { Faculty } from '@/types'

// ============================================================================
// Faculty Card Component
// ============================================================================

interface FacultyCardProps {
  faculty: Faculty
  universityId: string
  onDelete: (facultyId: string) => void
  isDeleting: boolean
}

function FacultyCard({ faculty, universityId, onDelete, isDeleting }: FacultyCardProps) {
  const [showMenu, setShowMenu] = useState(false)

  const handleDelete = () => {
    if (window.confirm(`¿Estas seguro de eliminar "${faculty.name}"?`)) {
      onDelete(faculty.id)
    }
    setShowMenu(false)
  }

  return (
    <div className="flex items-center gap-4 p-4 rounded-lg border border-gray-200 hover:border-gray-300 transition-colors">
      <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
        <School className="h-5 w-5 text-primary-600" />
      </div>
      <div className="flex-1">
        <h4 className="font-medium text-gray-900">{faculty.name}</h4>
        <p className="text-sm text-gray-500">{faculty.code}</p>
      </div>
      <div className="flex items-center gap-2">
        {faculty.is_active ? (
          <Badge variant="success">Activa</Badge>
        ) : (
          <Badge>Inactiva</Badge>
        )}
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
                to={`/universities/${universityId}/faculties/${faculty.id}`}
                className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
              >
                <Eye className="h-4 w-4" />
                Ver detalle
              </Link>
              <Link
                to={`/universities/${universityId}/faculties/${faculty.id}/edit`}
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

export function UniversityDetailPage() {
  const { id } = useParams<{ id: string }>()

  const {
    data: university,
    isLoading: isLoadingUniversity,
    isError: isErrorUniversity,
    error: errorUniversity,
  } = useUniversity(id)

  const {
    data: faculties,
    isLoading: isLoadingFaculties,
    isError: isErrorFaculties,
    error: errorFaculties,
  } = useFaculties(id)

  const deleteFaculty = useDeleteFaculty()

  const handleDeleteFaculty = (facultyId: string) => {
    deleteFaculty.mutate({ universityId: id!, facultyId })
  }

  if (isLoadingUniversity || isLoadingFaculties) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="h-8 w-8 animate-spin text-primary-600" />
      </div>
    )
  }

  if (isErrorUniversity) {
    return (
      <Card>
        <CardContent className="p-12 text-center">
          <AlertCircle className="h-12 w-12 mx-auto text-red-400 mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">Error al cargar</h3>
          <p className="text-gray-500 mb-4">
            {(errorUniversity as Error).message || 'No se pudo cargar la universidad'}
          </p>
          <Link to="/universities">
            <Button variant="outline">Volver a universidades</Button>
          </Link>
        </CardContent>
      </Card>
    )
  }

  if (!university) {
    return (
      <Card>
        <CardContent className="p-12 text-center">
          <p className="text-gray-500 mb-4">Universidad no encontrada</p>
          <Link to="/universities">
            <Button variant="outline">Volver a universidades</Button>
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
        <span className="text-gray-900">{university.name}</span>
      </div>

      {/* Header */}
      <div className="flex items-center gap-4">
        <Link
          to="/universities"
          className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div className="flex-1">
          <div className="flex items-center gap-3">
            <Building2 className="h-8 w-8 text-primary-600" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{university.name}</h1>
              <p className="text-gray-500 mt-1">{university.code}</p>
            </div>
            {university.is_active ? (
              <Badge variant="success">Activa</Badge>
            ) : (
              <Badge>Inactiva</Badge>
            )}
          </div>
        </div>
        <Link to={`/universities/${id}/edit`}>
          <Button variant="outline">
            <Edit className="h-4 w-4 mr-2" />
            Editar
          </Button>
        </Link>
      </div>

      {/* Faculties Section */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Facultades ({faculties?.length || 0})</CardTitle>
          <Link to={`/universities/${id}/faculties/new`}>
            <Button size="sm">
              <Plus className="h-4 w-4 mr-2" />
              Agregar Facultad
            </Button>
          </Link>
        </CardHeader>
        <CardContent>
          {isErrorFaculties ? (
            <div className="text-center py-8">
              <AlertCircle className="h-8 w-8 mx-auto text-red-400 mb-2" />
              <p className="text-gray-500">
                {(errorFaculties as Error).message || 'Error al cargar facultades'}
              </p>
            </div>
          ) : faculties && faculties.length > 0 ? (
            <div className="space-y-3">
              {faculties.map((faculty) => (
                <FacultyCard
                  key={faculty.id}
                  faculty={faculty}
                  universityId={id!}
                  onDelete={handleDeleteFaculty}
                  isDeleting={
                    deleteFaculty.isPending &&
                    deleteFaculty.variables?.facultyId === faculty.id
                  }
                />
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <School className="h-12 w-12 mx-auto text-gray-300 mb-2" />
              <p className="text-gray-500 mb-4">No hay facultades registradas</p>
              <Link to={`/universities/${id}/faculties/new`}>
                <Button>
                  <Plus className="h-4 w-4 mr-2" />
                  Crear Primera Facultad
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
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-500">Facultades</p>
              <p className="text-2xl font-bold text-gray-900">{faculties?.length || 0}</p>
            </div>
            <div className="p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-500">Carreras</p>
              <p className="text-2xl font-bold text-gray-900">
                {faculties?.reduce((acc) => acc + 0, 0) || 0}
              </p>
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