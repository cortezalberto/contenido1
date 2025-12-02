/**
 * Career Detail Page
 * Shows career details and list of subjects
 */

import { useParams, Link } from 'react-router-dom'
import {
  ArrowLeft,
  Edit,
  Plus,
  GraduationCap,
  BookOpen,
  MoreVertical,
  Loader2,
  AlertCircle,
  Trash2,
  Eye,
} from 'lucide-react'
import { useState } from 'react'
import { Button, Card, CardContent, CardHeader, CardTitle, Badge } from '@/components/ui'
import {
  useUniversity,
  useFaculty,
  useCareer,
  useSubjects,
  useDeleteSubject,
} from '@/hooks'
import type { Subject } from '@/types'

// ============================================================================
// Subject Card Component
// ============================================================================

interface SubjectCardProps {
  subject: Subject
  onDelete: (subjectId: string) => void
  isDeleting: boolean
}

function SubjectCard({ subject, onDelete, isDeleting }: SubjectCardProps) {
  const [showMenu, setShowMenu] = useState(false)

  const handleDelete = () => {
    if (window.confirm(`¿Estas seguro de eliminar "${subject.name}"?`)) {
      onDelete(subject.id)
    }
    setShowMenu(false)
  }

  return (
    <div className="flex items-center gap-4 p-4 rounded-lg border border-gray-200 hover:border-gray-300 transition-colors">
      <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
        <BookOpen className="h-5 w-5 text-primary-600" />
      </div>
      <div className="flex-1">
        <h4 className="font-medium text-gray-900">{subject.name}</h4>
        <p className="text-sm text-gray-500">
          {subject.code} • Semestre {subject.semester} • {subject.num_units} unidades
        </p>
      </div>
      <div className="flex items-center gap-2">
        {subject.status === 'completed' && <Badge variant="success">Completado</Badge>}
        {subject.status === 'published' && <Badge variant="primary">Publicado</Badge>}
        {subject.status === 'in_progress' && <Badge variant="warning">En progreso</Badge>}
        {subject.status === 'draft' && <Badge>Borrador</Badge>}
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
                to={`/subjects/${subject.id}`}
                className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
              >
                <Eye className="h-4 w-4" />
                Ver detalle
              </Link>
              <Link
                to={`/subjects/${subject.id}/edit`}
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

export function CareerDetailPage() {
  const { universityId, facultyId, careerId } = useParams<{
    universityId: string
    facultyId: string
    careerId: string
  }>()

  const { data: university, isLoading: isLoadingUniversity } = useUniversity(universityId)

  const { data: faculty, isLoading: isLoadingFaculty } = useFaculty(universityId, facultyId)

  const {
    data: career,
    isLoading: isLoadingCareer,
    isError: isErrorCareer,
    error: errorCareer,
  } = useCareer(universityId, facultyId, careerId)

  // Fetch subjects filtered by career_id
  const {
    data: subjectsResponse,
    isLoading: isLoadingSubjects,
    isError: isErrorSubjects,
    error: errorSubjects,
  } = useSubjects({ career_id: careerId, size: 100 })

  const deleteSubject = useDeleteSubject()

  const handleDeleteSubject = (subjectId: string) => {
    deleteSubject.mutate(subjectId)
  }

  if (isLoadingUniversity || isLoadingFaculty || isLoadingCareer || isLoadingSubjects) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="h-8 w-8 animate-spin text-primary-600" />
      </div>
    )
  }

  if (isErrorCareer) {
    return (
      <Card>
        <CardContent className="p-12 text-center">
          <AlertCircle className="h-12 w-12 mx-auto text-red-400 mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">Error al cargar</h3>
          <p className="text-gray-500 mb-4">
            {(errorCareer as Error).message || 'No se pudo cargar la carrera'}
          </p>
          <Link to={`/universities/${universityId}/faculties/${facultyId}`}>
            <Button variant="outline">Volver a facultad</Button>
          </Link>
        </CardContent>
      </Card>
    )
  }

  if (!career) {
    return (
      <Card>
        <CardContent className="p-12 text-center">
          <p className="text-gray-500 mb-4">Carrera no encontrada</p>
          <Link to={`/universities/${universityId}/faculties/${facultyId}`}>
            <Button variant="outline">Volver a facultad</Button>
          </Link>
        </CardContent>
      </Card>
    )
  }

  const subjects = subjectsResponse?.items || []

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
        <Link
          to={`/universities/${universityId}/faculties/${facultyId}`}
          className="hover:text-gray-700"
        >
          {faculty?.name || 'Facultad'}
        </Link>
        <span>/</span>
        <span className="text-gray-900">{career.name}</span>
      </div>

      {/* Header */}
      <div className="flex items-center gap-4">
        <Link
          to={`/universities/${universityId}/faculties/${facultyId}`}
          className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div className="flex-1">
          <div className="flex items-center gap-3">
            <GraduationCap className="h-8 w-8 text-primary-600" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{career.name}</h1>
              <p className="text-gray-500 mt-1">{career.code}</p>
            </div>
            <Badge>{career.duration_years} años</Badge>
          </div>
        </div>
        <Link to={`/universities/${universityId}/faculties/${facultyId}/careers/${careerId}/edit`}>
          <Button variant="outline">
            <Edit className="h-4 w-4 mr-2" />
            Editar
          </Button>
        </Link>
      </div>

      {/* Faculty Info Card */}
      <Card>
        <CardHeader>
          <CardTitle>Facultad y Universidad</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center">
              <GraduationCap className="h-5 w-5 text-gray-600" />
            </div>
            <div>
              <p className="font-medium text-gray-900">{faculty?.name}</p>
              <p className="text-sm text-gray-500">{faculty?.code}</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center">
              <GraduationCap className="h-5 w-5 text-gray-600" />
            </div>
            <div>
              <p className="font-medium text-gray-900">{university?.name}</p>
              <p className="text-sm text-gray-500">{university?.code}</p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Subjects Section */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Materias ({subjects.length})</CardTitle>
          <Link to={`/subjects/new?career_id=${careerId}`}>
            <Button size="sm">
              <Plus className="h-4 w-4 mr-2" />
              Agregar Materia
            </Button>
          </Link>
        </CardHeader>
        <CardContent>
          {isErrorSubjects ? (
            <div className="text-center py-8">
              <AlertCircle className="h-8 w-8 mx-auto text-red-400 mb-2" />
              <p className="text-gray-500">
                {(errorSubjects as Error).message || 'Error al cargar materias'}
              </p>
            </div>
          ) : subjects.length > 0 ? (
            <div className="space-y-3">
              {subjects.map((subject) => (
                <SubjectCard
                  key={subject.id}
                  subject={subject}
                  onDelete={handleDeleteSubject}
                  isDeleting={deleteSubject.isPending && deleteSubject.variables === subject.id}
                />
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <BookOpen className="h-12 w-12 mx-auto text-gray-300 mb-2" />
              <p className="text-gray-500 mb-4">No hay materias registradas</p>
              <Link to={`/subjects/new?career_id=${careerId}`}>
                <Button>
                  <Plus className="h-4 w-4 mr-2" />
                  Crear Primera Materia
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
              <p className="text-sm text-gray-500">Materias</p>
              <p className="text-2xl font-bold text-gray-900">{subjects.length}</p>
            </div>
            <div className="p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-500">Unidades totales</p>
              <p className="text-2xl font-bold text-gray-900">
                {subjects.reduce((acc, s) => acc + s.num_units, 0)}
              </p>
            </div>
            <div className="p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-500">Contenido generado</p>
              <p className="text-2xl font-bold text-gray-900">
                {subjects.filter((s) => s.status === 'completed' || s.status === 'published').length}
              </p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}