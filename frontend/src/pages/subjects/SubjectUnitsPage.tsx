/**
 * Subject Units Management Page
 * Allows creating, editing, and deleting units for a subject
 */

import { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import {
  ArrowLeft,
  Plus,
  Trash2,
  Edit,
  BookOpen,
  GripVertical,
} from 'lucide-react'
import {
  Button,
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  Badge,
} from '@/components/ui'
import { SubjectDetailSkeleton } from '@/components/ui/skeleton'
import {
  useSubject,
  useSubjectUnits,
  useCreateUnit,
  useDeleteUnit,
  useUpdateUnit,
} from '@/hooks'

// ============================================================================
// Inline Form for Creating Units
// ============================================================================

interface UnitFormProps {
  onSubmit: (data: { title: string; description?: string }) => void
  onCancel: () => void
  isSubmitting: boolean
}

function UnitForm({ onSubmit, onCancel, isSubmitting }: UnitFormProps) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (title.trim()) {
      onSubmit({ title: title.trim(), description: description.trim() || undefined })
    }
  }

  return (
    <form onSubmit={handleSubmit} className="p-4 bg-gray-50 rounded-lg border border-dashed border-gray-300">
      <div className="space-y-3">
        <input
          type="text"
          placeholder="Título de la unidad"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
          autoFocus
          disabled={isSubmitting}
        />
        <textarea
          placeholder="Descripción (opcional)"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
          rows={2}
          disabled={isSubmitting}
        />
      </div>
      <div className="flex gap-2 mt-3">
        <Button type="submit" size="sm" disabled={isSubmitting || !title.trim()}>
          {isSubmitting ? 'Guardando...' : 'Crear Unidad'}
        </Button>
        <Button type="button" variant="outline" size="sm" onClick={onCancel} disabled={isSubmitting}>
          Cancelar
        </Button>
      </div>
    </form>
  )
}

// ============================================================================
// Main Component
// ============================================================================

export function SubjectUnitsPage() {
  const { id } = useParams<{ id: string }>()
  const [showForm, setShowForm] = useState(false)

  // React Query hooks
  const {
    data: subject,
    isLoading: isLoadingSubject,
    isError: isSubjectError,
  } = useSubject(id)

  const {
    data: units = [],
    isLoading: isLoadingUnits,
  } = useSubjectUnits(id)

  const createUnit = useCreateUnit()
  const deleteUnit = useDeleteUnit()
  const updateUnit = useUpdateUnit()

  const isLoading = isLoadingSubject || isLoadingUnits

  if (isLoading) {
    return <SubjectDetailSkeleton />
  }

  if (isSubjectError || !subject) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">Materia no encontrada</p>
        <Link to="/academic" className="text-primary-600 hover:underline">
          Volver a estructura académica
        </Link>
      </div>
    )
  }

  const handleCreateUnit = (data: { title: string; description?: string }) => {
    if (!id) return
    createUnit.mutate(
      { subjectId: id, data },
      {
        onSuccess: () => {
          setShowForm(false)
        },
      }
    )
  }

  const handleDeleteUnit = (unitId: string, unitTitle: string) => {
    if (!id) return
    if (window.confirm(`¿Eliminar la unidad "${unitTitle}"?`)) {
      deleteUnit.mutate({ subjectId: id, unitId })
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Link
            to="/academic"
            className="flex items-center gap-1 text-gray-500 hover:text-gray-700"
          >
            <ArrowLeft className="h-4 w-4" />
            Volver
          </Link>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{subject.name}</h1>
            <p className="text-gray-500">
              {subject.code} • Gestionar Unidades
            </p>
          </div>
        </div>
        <Button onClick={() => setShowForm(true)} disabled={showForm}>
          <Plus className="h-4 w-4 mr-2" />
          Nueva Unidad
        </Button>
      </div>

      {/* Units List */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BookOpen className="h-5 w-5 text-green-600" />
            Unidades ({units.length})
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {showForm && (
              <UnitForm
                onSubmit={handleCreateUnit}
                onCancel={() => setShowForm(false)}
                isSubmitting={createUnit.isPending}
              />
            )}

            {units.length === 0 && !showForm ? (
              <div className="text-center py-8 text-gray-500">
                <BookOpen className="h-12 w-12 mx-auto mb-3 text-gray-300" />
                <p>No hay unidades creadas</p>
                <p className="text-sm">Haz clic en "Nueva Unidad" para agregar una</p>
              </div>
            ) : (
              units.map((unit) => (
                <div
                  key={unit.id}
                  className="flex items-center gap-3 p-4 bg-white border border-gray-200 rounded-lg hover:border-gray-300 transition-colors"
                >
                  <div className="text-gray-400 cursor-move">
                    <GripVertical className="h-5 w-5" />
                  </div>

                  <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center flex-shrink-0">
                    <span className="text-green-700 font-bold">{unit.number}</span>
                  </div>

                  <div className="flex-1 min-w-0">
                    <h4 className="font-medium text-gray-900 truncate">
                      {unit.title || `Unidad ${unit.number}`}
                    </h4>
                    {unit.description && (
                      <p className="text-sm text-gray-500 truncate">{unit.description}</p>
                    )}
                  </div>

                  <div className="flex items-center gap-2">
                    <Badge
                      variant={
                        unit.status === 'complete'
                          ? 'success'
                          : unit.status === 'content_ready'
                          ? 'primary'
                          : 'default'
                      }
                    >
                      {unit.status === 'empty'
                        ? 'Vacía'
                        : unit.status === 'generating'
                        ? 'Generando'
                        : unit.status === 'content_ready'
                        ? 'Contenido listo'
                        : unit.status === 'complete'
                        ? 'Completa'
                        : unit.status}
                    </Badge>

                    <Link
                      to={`/subjects/${id}/units/${unit.id}/edit`}
                      className="p-2 text-gray-400 hover:text-primary-600 rounded-lg hover:bg-gray-100"
                    >
                      <Edit className="h-4 w-4" />
                    </Link>

                    <button
                      onClick={() => handleDeleteUnit(unit.id, unit.title || `Unidad ${unit.number}`)}
                      disabled={deleteUnit.isPending}
                      className="p-2 text-gray-400 hover:text-red-600 rounded-lg hover:bg-gray-100 disabled:opacity-50"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        </CardContent>
      </Card>

      {/* Info Card */}
      <Card>
        <CardContent className="py-4">
          <div className="flex items-center gap-4 text-sm text-gray-600">
            <span>Total: {units.length} unidades</span>
            <span>•</span>
            <span>
              Con contenido: {units.filter((u) => u.has_content).length}
            </span>
            <span>•</span>
            <span>
              Completas: {units.filter((u) => u.status === 'complete').length}
            </span>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}