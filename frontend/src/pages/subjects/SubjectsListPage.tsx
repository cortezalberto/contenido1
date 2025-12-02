/**
 * Subjects List Page
 * Displays paginated list of subjects with search and filtering
 */

import { useState, useMemo, memo } from 'react'
import { Link } from 'react-router-dom'
import { Plus, Search, BookOpen, MoreVertical, Edit, Trash2, Eye, AlertCircle } from 'lucide-react'
import { Button, Card, CardContent, Input, SubjectStatusBadge } from '@/components/ui'
import { SubjectListSkeleton } from '@/components/ui/skeleton'
import { useSubjects, useDeleteSubject, usePrefetchSubject, usePagination, formatPaginationText } from '@/hooks'
import type { Subject } from '@/types'

interface SubjectCardProps {
  subject: Subject
  onDelete: (id: string) => void
  isDeleting: boolean
  onHover: (id: string) => void
}

/**
 * Memoized SubjectCard component to prevent unnecessary re-renders
 * Only re-renders when subject, isDeleting state, or callbacks change
 */
const SubjectCard = memo(function SubjectCard({
  subject,
  onDelete,
  isDeleting,
  onHover
}: SubjectCardProps) {
  const [showMenu, setShowMenu] = useState(false)

  const handleDelete = () => {
    if (window.confirm(`¿Estas seguro de eliminar "${subject.name}"?`)) {
      onDelete(subject.id)
    }
    setShowMenu(false)
  }

  return (
    <Card
      className="hover:shadow-md transition-shadow"
      onMouseEnter={() => onHover(subject.id)}
    >
      <CardContent className="p-6">
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
              <BookOpen className="h-5 w-5 text-primary-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">{subject.name}</h3>
              <p className="text-sm text-gray-500">{subject.code}</p>
            </div>
          </div>
          <div className="relative">
            <button
              className="p-1 rounded hover:bg-gray-100"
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

        <div className="mt-4 flex items-center gap-2">
          <SubjectStatusBadge status={subject.status} />
          <span className="text-sm text-gray-500">Semestre {subject.semester}</span>
        </div>

        <div className="mt-4 pt-4 border-t border-gray-200">
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-500">{subject.num_units} unidades</span>
            <span className="text-gray-500">{subject.units_completed || 0} completadas</span>
          </div>
        </div>

        <Link
          to={`/subjects/${subject.id}`}
          className="mt-4 block w-full text-center py-2 text-sm text-primary-600 hover:text-primary-700 font-medium"
        >
          Ver detalles
        </Link>
      </CardContent>
    </Card>
  )
})

// ============================================================================
// Empty State
// ============================================================================

function EmptyState({ hasSearch }: { hasSearch: boolean }) {
  if (hasSearch) {
    return (
      <Card>
        <CardContent className="p-12 text-center">
          <Search className="h-12 w-12 mx-auto text-gray-300 mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Sin resultados
          </h3>
          <p className="text-gray-500">
            No se encontraron materias con ese criterio de busqueda
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardContent className="p-12 text-center">
        <BookOpen className="h-12 w-12 mx-auto text-gray-300 mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">No hay materias</h3>
        <p className="text-gray-500 mb-4">Comienza creando tu primera materia</p>
        <Link to="/subjects/new">
          <Button>
            <Plus className="h-4 w-4 mr-2" />
            Crear Materia
          </Button>
        </Link>
      </CardContent>
    </Card>
  )
}

// ============================================================================
// Error State
// ============================================================================

function ErrorState({ error, onRetry }: { error: Error; onRetry: () => void }) {
  return (
    <Card>
      <CardContent className="p-12 text-center">
        <AlertCircle className="h-12 w-12 mx-auto text-red-400 mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">Error al cargar</h3>
        <p className="text-gray-500 mb-4">
          {error.message || 'No se pudieron cargar las materias'}
        </p>
        <Button onClick={onRetry} variant="outline">
          Reintentar
        </Button>
      </CardContent>
    </Card>
  )
}

// ============================================================================
// Main Component
// ============================================================================

export function SubjectsListPage() {
  const [search, setSearch] = useState('')

  // Pagination with URL sync
  const { pagination, setPage, getMeta, queryParams } = usePagination({
    defaultSize: 12,
    syncWithUrl: true,
  })

  // Fetch subjects with React Query
  const {
    data: subjectsResponse,
    isLoading,
    isError,
    error,
    refetch,
  } = useSubjects(queryParams)

  // Delete mutation
  const deleteSubject = useDeleteSubject()

  // Prefetch on hover for faster navigation
  const prefetchSubject = usePrefetchSubject()

  // Filter subjects client-side for instant search feedback
  const filteredSubjects = useMemo(() => {
    if (!subjectsResponse?.items) return []
    if (!search.trim()) return subjectsResponse.items

    const searchLower = search.toLowerCase()
    return subjectsResponse.items.filter(
      (subject) =>
        subject.name.toLowerCase().includes(searchLower) ||
        subject.code.toLowerCase().includes(searchLower)
    )
  }, [subjectsResponse?.items, search])

  // Pagination meta
  const paginationMeta = getMeta(subjectsResponse)

  // Handle delete
  const handleDelete = (id: string) => {
    deleteSubject.mutate(id)
  }

  // Handle prefetch on hover
  const handlePrefetch = (id: string) => {
    prefetchSubject(id)
  }

  // Render loading state
  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Materias</h1>
            <p className="text-gray-500 mt-1">Gestiona tus materias y su contenido</p>
          </div>
        </div>
        <SubjectListSkeleton />
      </div>
    )
  }

  // Render error state
  if (isError) {
    return (
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Materias</h1>
            <p className="text-gray-500 mt-1">Gestiona tus materias y su contenido</p>
          </div>
        </div>
        <ErrorState error={error as Error} onRetry={() => refetch()} />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Materias</h1>
          <p className="text-gray-500 mt-1">
            {formatPaginationText(pagination.page, pagination.size, paginationMeta.total, 'materias')}
          </p>
        </div>
        <Link to="/subjects/new">
          <Button>
            <Plus className="h-4 w-4 mr-2" />
            Nueva Materia
          </Button>
        </Link>
      </div>

      {/* Search */}
      <Card>
        <CardContent className="p-4">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
            <Input
              type="text"
              placeholder="Buscar materias..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-9"
            />
          </div>
        </CardContent>
      </Card>

      {/* Subjects Grid */}
      {filteredSubjects.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredSubjects.map((subject) => (
            <SubjectCard
              key={subject.id}
              subject={subject}
              onDelete={handleDelete}
              isDeleting={deleteSubject.isPending && deleteSubject.variables === subject.id}
              onHover={handlePrefetch}
            />
          ))}
        </div>
      ) : (
        <EmptyState hasSearch={!!search.trim()} />
      )}

      {/* Pagination */}
      {paginationMeta.pages > 1 && !search.trim() && (
        <div className="flex justify-center items-center gap-4">
          <Button
            variant="outline"
            disabled={!paginationMeta.hasPrevPage}
            onClick={() => setPage(pagination.page - 1)}
          >
            Anterior
          </Button>
          <span className="text-sm text-gray-500">
            Pagina {paginationMeta.page} de {paginationMeta.pages}
          </span>
          <Button
            variant="outline"
            disabled={!paginationMeta.hasNextPage}
            onClick={() => setPage(pagination.page + 1)}
          >
            Siguiente
          </Button>
        </div>
      )}
    </div>
  )
}