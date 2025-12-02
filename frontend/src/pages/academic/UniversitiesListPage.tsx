/**
 * Universities List Page
 * Displays paginated list of universities with search and filtering
 */

import { useState, useMemo, memo } from 'react'
import { Link } from 'react-router-dom'
import { Plus, Search, Building2, MoreVertical, Edit, Trash2, Eye, AlertCircle } from 'lucide-react'
import { Button, Card, CardContent, Badge, Input } from '@/components/ui'
import { SubjectListSkeleton } from '@/components/ui/skeleton'
import { useUniversities, useDeleteUniversity, usePagination, formatPaginationText } from '@/hooks'
import type { University } from '@/types'

// ============================================================================
// Helper Components
// ============================================================================

interface UniversityCardProps {
  university: University
  onDelete: (id: string) => void
  isDeleting: boolean
  facultiesCount?: number
}

/**
 * Memoized UniversityCard component to prevent unnecessary re-renders
 */
const UniversityCard = memo(function UniversityCard({
  university,
  onDelete,
  isDeleting,
  facultiesCount = 0,
}: UniversityCardProps) {
  const [showMenu, setShowMenu] = useState(false)

  const handleDelete = () => {
    if (window.confirm(`¿Estas seguro de eliminar "${university.name}"?`)) {
      onDelete(university.id)
    }
    setShowMenu(false)
  }

  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardContent className="p-6">
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
              <Building2 className="h-5 w-5 text-primary-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">{university.name}</h3>
              <p className="text-sm text-gray-500">{university.code}</p>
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
                  to={`/universities/${university.id}`}
                  className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                >
                  <Eye className="h-4 w-4" />
                  Ver detalle
                </Link>
                <Link
                  to={`/universities/${university.id}/edit`}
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
          {university.is_active ? (
            <Badge variant="success">Activa</Badge>
          ) : (
            <Badge>Inactiva</Badge>
          )}
          <span className="text-sm text-gray-500">{facultiesCount} facultades</span>
        </div>

        <Link
          to={`/universities/${university.id}`}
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
            No se encontraron universidades con ese criterio de busqueda
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardContent className="p-12 text-center">
        <Building2 className="h-12 w-12 mx-auto text-gray-300 mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">No hay universidades</h3>
        <p className="text-gray-500 mb-4">Comienza creando tu primera universidad</p>
        <Link to="/universities/new">
          <Button>
            <Plus className="h-4 w-4 mr-2" />
            Crear Universidad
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
          {error.message || 'No se pudieron cargar las universidades'}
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

export function UniversitiesListPage() {
  const [search, setSearch] = useState('')

  // Pagination with URL sync
  const { pagination, setPage, getMeta, queryParams } = usePagination({
    defaultSize: 12,
    syncWithUrl: true,
  })

  // Fetch universities with React Query
  const {
    data: universitiesResponse,
    isLoading,
    isError,
    error,
    refetch,
  } = useUniversities(queryParams)

  // Delete mutation
  const deleteUniversity = useDeleteUniversity()

  // Filter universities client-side for instant search feedback
  const filteredUniversities = useMemo(() => {
    if (!universitiesResponse?.items) return []
    if (!search.trim()) return universitiesResponse.items

    const searchLower = search.toLowerCase()
    return universitiesResponse.items.filter(
      (university) =>
        university.name.toLowerCase().includes(searchLower) ||
        university.code.toLowerCase().includes(searchLower)
    )
  }, [universitiesResponse?.items, search])

  // Pagination meta
  const paginationMeta = getMeta(universitiesResponse)

  // Handle delete
  const handleDelete = (id: string) => {
    deleteUniversity.mutate(id)
  }

  // Render loading state
  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Universidades</h1>
            <p className="text-gray-500 mt-1">Gestiona las universidades del sistema</p>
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
            <h1 className="text-2xl font-bold text-gray-900">Universidades</h1>
            <p className="text-gray-500 mt-1">Gestiona las universidades del sistema</p>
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
          <h1 className="text-2xl font-bold text-gray-900">Universidades</h1>
          <p className="text-gray-500 mt-1">
            {formatPaginationText(pagination.page, pagination.size, paginationMeta.total, 'universidades')}
          </p>
        </div>
        <Link to="/universities/new">
          <Button>
            <Plus className="h-4 w-4 mr-2" />
            Nueva Universidad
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
              placeholder="Buscar universidades..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-9"
            />
          </div>
        </CardContent>
      </Card>

      {/* Universities Grid */}
      {filteredUniversities.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredUniversities.map((university) => (
            <UniversityCard
              key={university.id}
              university={university}
              onDelete={handleDelete}
              isDeleting={deleteUniversity.isPending && deleteUniversity.variables === university.id}
              facultiesCount={0}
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