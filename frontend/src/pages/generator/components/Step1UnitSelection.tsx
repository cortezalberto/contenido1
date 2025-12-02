/**
 * Step 1: Unit Selection Component
 * Cascading selectors for navigating academic hierarchy
 * (University -> Faculty -> Career -> Subject -> Unit)
 */

import { useState, useMemo, memo } from 'react'
import { Link } from 'react-router-dom'
import {
  Building2,
  GraduationCap,
  BookOpen,
  FileText,
  Loader2,
  BookMarked,
  Edit,
  Save,
  X,
  Eye,
  Trash2,
  AlertTriangle,
  BookText,
} from 'lucide-react'
import { Button, Card, CardContent, DropdownMenu, Modal } from '@/components/ui'
import {
  useUniversities,
  useFaculties,
  useCareers,
  useSubjects,
  useSubjectUnits,
  useUpdateUnit,
  useDeleteUnit,
} from '@/hooks'
import type { Unit, WizardData } from '@/types'
import { CascadingSelect } from './CascadingSelect'

// ============================================================================
// Props Interface
// ============================================================================

export interface Step1Props {
  data: WizardData
  onChange: (updates: Partial<WizardData>) => void
}

// ============================================================================
// Unit Card Component (extracted for memoization)
// ============================================================================

interface UnitCardProps {
  unit: Unit
  isSelected: boolean
  isEditing: boolean
  editTitle: string
  editDescription: string
  onSelect: () => void
  onStartEdit: () => void
  onCancelEdit: () => void
  onSaveEdit: () => void
  onDelete: () => void
  onViewDetails: () => void
  onEditLearningContext: () => void
  onEditTitleChange: (value: string) => void
  onEditDescriptionChange: (value: string) => void
  isSaving: boolean
}

const UnitCard = memo(function UnitCard({
  unit,
  isSelected,
  isEditing,
  editTitle,
  editDescription,
  onSelect,
  onStartEdit,
  onCancelEdit,
  onSaveEdit,
  onDelete,
  onViewDetails,
  onEditLearningContext,
  onEditTitleChange,
  onEditDescriptionChange,
  isSaving,
}: UnitCardProps) {
  const menuItems = [
    {
      label: 'Ver detalles',
      icon: <Eye className="h-4 w-4" />,
      onClick: onViewDetails,
    },
    {
      label: 'Editar',
      icon: <Edit className="h-4 w-4" />,
      onClick: onStartEdit,
    },
    {
      label: 'Eliminar',
      icon: <Trash2 className="h-4 w-4" />,
      onClick: onDelete,
      variant: 'danger' as const,
    },
  ]

  return (
    <div
      onClick={() => !isEditing && onSelect()}
      className={`relative p-4 border rounded-lg transition-all cursor-pointer ${
        isSelected
          ? 'border-primary-500 bg-primary-50 ring-2 ring-primary-200'
          : 'border-gray-200 hover:border-primary-300 hover:bg-gray-50'
      }`}
    >
      {isEditing ? (
        <div className="space-y-3" onClick={(e) => e.stopPropagation()}>
          <input
            type="text"
            value={editTitle}
            onChange={(e) => onEditTitleChange(e.target.value)}
            placeholder="Titulo de la unidad"
            className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            autoFocus
          />
          <textarea
            value={editDescription}
            onChange={(e) => onEditDescriptionChange(e.target.value)}
            placeholder="Descripcion (opcional)"
            rows={2}
            className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-2 focus:ring-primary-500 focus:border-primary-500 resize-none"
          />
          <div className="flex justify-end gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={onCancelEdit}
              disabled={isSaving}
            >
              <X className="h-3 w-3" />
            </Button>
            <Button
              size="sm"
              onClick={onSaveEdit}
              disabled={isSaving || !editTitle.trim()}
            >
              {isSaving ? (
                <Loader2 className="h-3 w-3 animate-spin" />
              ) : (
                <Save className="h-3 w-3" />
              )}
            </Button>
          </div>
        </div>
      ) : (
        <>
          {/* Dropdown Menu - Top Right */}
          <div className="absolute top-2 right-2 z-10">
            <DropdownMenu items={menuItems} />
          </div>

          {/* Card Content */}
          <div className="pr-6">
            <div className="flex items-center gap-2 mb-1">
              {/* Circle color logic: red=empty, yellow=has learning_context, green=has content */}
              <span className={`flex items-center justify-center w-6 h-6 rounded-full text-xs font-bold ${
                unit.has_content
                  ? 'bg-green-100 text-green-700'
                  : unit.learning_context
                    ? 'bg-yellow-100 text-yellow-700'
                    : 'bg-red-100 text-red-700'
              }`}>
                {unit.number}
              </span>
              <span
                className="font-medium text-gray-900 truncate cursor-pointer hover:text-primary-600"
                onClick={(e) => {
                  e.stopPropagation()
                  onStartEdit()
                }}
                title="Clic para editar título"
              >
                {unit.title || `Unidad ${unit.number}`}
              </span>
              <button
                type="button"
                onClick={(e) => {
                  e.stopPropagation()
                  onStartEdit()
                }}
                className="p-1 rounded-md text-gray-400 hover:text-primary-600 hover:bg-gray-100 transition-colors"
                title="Editar título"
              >
                <Edit className="h-3 w-3" />
              </button>
              {/* Learning Context Icon */}
              <button
                type="button"
                onClick={(e) => {
                  e.stopPropagation()
                  onEditLearningContext()
                }}
                className={`p-1 rounded-md transition-colors hover:bg-gray-100 ${
                  unit.has_content
                    ? 'text-green-600'
                    : unit.learning_context
                      ? 'text-yellow-600'
                      : 'text-red-400'
                }`}
                title={
                  unit.has_content
                    ? "Contenido generado"
                    : unit.learning_context
                      ? "Contexto de aprendizaje configurado"
                      : "Agregar objetivos y contenidos"
                }
                aria-label="Editar contexto de aprendizaje"
              >
                <BookText className="h-4 w-4" />
              </button>
            </div>
            {unit.description ? (
              <p className="text-xs text-gray-500 line-clamp-2 ml-8">{unit.description}</p>
            ) : (
              <p className="text-xs text-gray-400 italic ml-8">Sin descripcion</p>
            )}
          </div>
        </>
      )}
    </div>
  )
})

// ============================================================================
// Main Component
// ============================================================================

export const Step1UnitSelection = memo(function Step1UnitSelection({ data, onChange }: Step1Props) {
  // Data fetching
  const { data: universitiesResponse, isLoading: loadingUniversities } = useUniversities({ size: 100 })
  const { data: faculties, isLoading: loadingFaculties } = useFaculties(data.university_id ?? undefined)
  const { data: careers, isLoading: loadingCareers } = useCareers(
    data.university_id ?? undefined,
    data.faculty_id ?? undefined
  )
  const subjectsParams = useMemo(
    () => (data.career_id ? { career_id: data.career_id, size: 100 } : undefined),
    [data.career_id]
  )
  const { data: subjectsResponse, isLoading: loadingSubjects } = useSubjects(subjectsParams)
  const { data: units, isLoading: loadingUnits } = useSubjectUnits(data.subject_id ?? undefined)

  const universities = useMemo(() => universitiesResponse?.items ?? [], [universitiesResponse])
  const subjects = useMemo(() => subjectsResponse?.items ?? [], [subjectsResponse])

  // Edit unit state
  const [editingUnitId, setEditingUnitId] = useState<string | null>(null)
  const [editTitle, setEditTitle] = useState('')
  const [editDescription, setEditDescription] = useState('')
  const updateUnit = useUpdateUnit()
  const deleteUnit = useDeleteUnit()

  // Modal states
  const [viewingUnit, setViewingUnit] = useState<Unit | null>(null)
  const [deletingUnit, setDeletingUnit] = useState<Unit | null>(null)
  const [learningContextUnit, setLearningContextUnit] = useState<Unit | null>(null)
  const [learningContextText, setLearningContextText] = useState('')

  // Handlers
  const handleStartEdit = (unit: Unit) => {
    setEditTitle(unit.title || '')
    setEditDescription(unit.description || '')
    setEditingUnitId(unit.id)
  }

  const handleCancelEdit = () => {
    setEditingUnitId(null)
    setEditTitle('')
    setEditDescription('')
  }

  const handleSaveEdit = (unitId: string) => {
    if (!data.subject_id) return

    updateUnit.mutate(
      {
        subjectId: data.subject_id,
        unitId: unitId,
        data: {
          title: editTitle,
          description: editDescription,
        },
      },
      {
        onSuccess: () => {
          setEditingUnitId(null)
          setEditTitle('')
          setEditDescription('')
        },
      }
    )
  }

  const handleDeleteUnit = (unit: Unit) => {
    if (!data.subject_id) return

    deleteUnit.mutate(
      {
        subjectId: data.subject_id,
        unitId: unit.id,
      },
      {
        onSuccess: () => {
          setDeletingUnit(null)
          if (data.unit_id === unit.id) {
            onChange({ unit_id: null })
          }
        },
      }
    )
  }

  const handleSaveLearningContext = () => {
    if (!learningContextUnit || !data.subject_id) return

    updateUnit.mutate(
      {
        subjectId: data.subject_id,
        unitId: learningContextUnit.id,
        data: {
          learning_context: learningContextText || undefined,
        },
      },
      {
        onSuccess: () => {
          setLearningContextUnit(null)
          setLearningContextText('')
        },
      }
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-gray-900 mb-2">Selecciona la Unidad</h2>
        <p className="text-sm text-gray-500">
          Navega por la estructura academica para seleccionar la unidad que deseas configurar y generar contenido.
        </p>
      </div>

      {/* Cascading Selectors */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <CascadingSelect
          label="Universidad"
          icon={<Building2 className="h-4 w-4 text-primary-600" />}
          options={universities}
          value={data.university_id}
          onChange={(id) => onChange({
            university_id: id,
            faculty_id: null,
            career_id: null,
            subject_id: null,
            unit_id: null,
          })}
          placeholder="Seleccionar universidad..."
          isLoading={loadingUniversities}
        />

        <CascadingSelect
          label="Facultad"
          icon={<GraduationCap className="h-4 w-4 text-amber-600" />}
          options={faculties ?? []}
          value={data.faculty_id}
          onChange={(id) => onChange({
            faculty_id: id,
            career_id: null,
            subject_id: null,
            unit_id: null,
          })}
          placeholder="Seleccionar facultad..."
          disabled={!data.university_id}
          isLoading={loadingFaculties && !!data.university_id}
        />

        <CascadingSelect
          label="Carrera"
          icon={<BookOpen className="h-4 w-4 text-green-600" />}
          options={careers ?? []}
          value={data.career_id}
          onChange={(id) => onChange({
            career_id: id,
            subject_id: null,
            unit_id: null,
          })}
          placeholder="Seleccionar carrera..."
          disabled={!data.faculty_id}
          isLoading={loadingCareers && !!data.faculty_id}
        />

        <CascadingSelect
          label="Materia"
          icon={<FileText className="h-4 w-4 text-purple-600" />}
          options={subjects}
          value={data.subject_id}
          onChange={(id) => onChange({
            subject_id: id,
            unit_id: null,
          })}
          placeholder="Seleccionar materia..."
          disabled={!data.career_id}
          isLoading={loadingSubjects && !!data.career_id}
        />
      </div>

      {/* Unit Selection Grid */}
      {data.subject_id && (
        <div className="space-y-3">
          <label className="flex items-center gap-2 text-sm font-medium text-gray-700">
            <BookMarked className="h-4 w-4 text-indigo-600" />
            Unidad
          </label>

          {loadingUnits ? (
            <div className="flex items-center justify-center py-8">
              <Loader2 className="h-6 w-6 animate-spin text-primary-500" />
            </div>
          ) : units && units.length > 0 ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {units
                .sort((a, b) => a.number - b.number)
                .map((unit) => (
                  <UnitCard
                    key={unit.id}
                    unit={unit}
                    isSelected={data.unit_id === unit.id}
                    isEditing={editingUnitId === unit.id}
                    editTitle={editTitle}
                    editDescription={editDescription}
                    onSelect={() => onChange({ unit_id: unit.id })}
                    onStartEdit={() => handleStartEdit(unit)}
                    onCancelEdit={handleCancelEdit}
                    onSaveEdit={() => handleSaveEdit(unit.id)}
                    onDelete={() => setDeletingUnit(unit)}
                    onViewDetails={() => setViewingUnit(unit)}
                    onEditLearningContext={() => {
                      setLearningContextUnit(unit)
                      setLearningContextText(unit.learning_context || '')
                    }}
                    onEditTitleChange={setEditTitle}
                    onEditDescriptionChange={setEditDescription}
                    isSaving={updateUnit.isPending}
                  />
                ))}
            </div>
          ) : (
            <Card>
              <CardContent className="py-8 text-center">
                <FileText className="h-10 w-10 text-gray-300 mx-auto mb-3" />
                <p className="text-gray-500">No hay unidades en esta materia</p>
                <Link to={`/subjects/${data.subject_id}`} className="mt-3 inline-block">
                  <Button variant="outline" size="sm">
                    Crear unidades
                  </Button>
                </Link>
              </CardContent>
            </Card>
          )}
        </div>
      )}

      {/* View Unit Modal */}
      <Modal
        isOpen={!!viewingUnit}
        onClose={() => setViewingUnit(null)}
        title={`Unidad ${viewingUnit?.number}: ${viewingUnit?.title}`}
      >
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-500 mb-1">Titulo</label>
            <p className="text-gray-900">{viewingUnit?.title}</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500 mb-1">Descripcion</label>
            <p className="text-gray-900">{viewingUnit?.description || 'Sin descripcion'}</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-500 mb-1">Numero</label>
            <p className="text-gray-900">{viewingUnit?.number}</p>
          </div>
          <div className="flex justify-end pt-4">
            <Button variant="outline" onClick={() => setViewingUnit(null)}>
              Cerrar
            </Button>
          </div>
        </div>
      </Modal>

      {/* Delete Confirmation Modal */}
      <Modal
        isOpen={!!deletingUnit}
        onClose={() => setDeletingUnit(null)}
        title="Eliminar Unidad"
      >
        <div className="space-y-4">
          <div className="flex items-start gap-3 p-4 bg-red-50 rounded-lg">
            <AlertTriangle className="h-5 w-5 text-red-600 mt-0.5" />
            <div>
              <p className="text-sm text-red-800">
                Esta a punto de eliminar la unidad <strong>{deletingUnit?.title}</strong>.
                Esta accion no se puede deshacer.
              </p>
            </div>
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <Button
              variant="outline"
              onClick={() => setDeletingUnit(null)}
              disabled={deleteUnit.isPending}
            >
              Cancelar
            </Button>
            <Button
              variant="danger"
              onClick={() => deletingUnit && handleDeleteUnit(deletingUnit)}
              disabled={deleteUnit.isPending}
            >
              {deleteUnit.isPending ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  Eliminando...
                </>
              ) : (
                <>
                  <Trash2 className="h-4 w-4 mr-2" />
                  Eliminar
                </>
              )}
            </Button>
          </div>
        </div>
      </Modal>

      {/* Learning Context Modal */}
      <Modal
        isOpen={!!learningContextUnit}
        onClose={() => {
          setLearningContextUnit(null)
          setLearningContextText('')
        }}
        title={`Contexto de Aprendizaje - Unidad ${learningContextUnit?.number}`}
      >
        <div className="space-y-4">
          <div className="flex items-start gap-3 p-4 bg-blue-50 rounded-lg">
            <BookText className="h-5 w-5 text-blue-600 mt-0.5" />
            <div>
              <p className="text-sm text-blue-800">
                Define los <strong>objetivos</strong>, <strong>resultados de aprendizaje</strong> y <strong>contenidos</strong> de esta unidad.
              </p>
              <p className="text-xs text-blue-600 mt-1">
                Esta informacion se usara para generar contenido mas preciso y alineado con los objetivos educativos.
              </p>
            </div>
          </div>

          <div className="space-y-2">
            <label className="block text-sm font-medium text-gray-700">
              Objetivos, Resultados de Aprendizaje y Contenidos
            </label>
            <textarea
              value={learningContextText}
              onChange={(e) => setLearningContextText(e.target.value)}
              placeholder={`Ejemplo:

OBJETIVOS:
- Comprender los conceptos fundamentales de...
- Aplicar tecnicas de...

RESULTADOS DE APRENDIZAJE:
- El estudiante sera capaz de identificar...
- El estudiante podra implementar...

CONTENIDOS:
- Introduccion a...
- Tipos de...
- Algoritmos de...`}
              rows={12}
              className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 resize-none"
            />
            <p className="text-xs text-gray-500">
              Puedes usar formato libre. Incluye todos los detalles que consideres relevantes para la generacion del contenido.
            </p>
          </div>

          <div className="flex justify-end gap-3 pt-2">
            <Button
              variant="outline"
              onClick={() => {
                setLearningContextUnit(null)
                setLearningContextText('')
              }}
              disabled={updateUnit.isPending}
            >
              Cancelar
            </Button>
            <Button
              onClick={handleSaveLearningContext}
              disabled={updateUnit.isPending}
            >
              {updateUnit.isPending ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  Guardando...
                </>
              ) : (
                <>
                  <Save className="h-4 w-4 mr-2" />
                  Guardar
                </>
              )}
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  )
})