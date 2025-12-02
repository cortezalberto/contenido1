/**
 * Academic Browser Page
 * Unified page with cascading selects to browse and manage the academic hierarchy
 * Universidad → Facultad → Carrera → Materia
 */

import { useState, useMemo, memo } from 'react'
import { Link } from 'react-router-dom'
import {
  Building2,
  GraduationCap,
  BookOpen,
  FileText,
  Plus,
  Edit,
  Trash2,
  ChevronRight,
  FolderOpen,
} from 'lucide-react'
import { Button, Card, CardContent, CardHeader, CardTitle, Badge } from '@/components/ui'
import { SubjectListSkeleton } from '@/components/ui/skeleton'
import {
  useUniversities,
  useFaculties,
  useCareers,
  useCreateFaculty,
  useDeleteFaculty,
  useCreateCareer,
  useDeleteCareer,
  useSubjects,
  useCreateSubject,
  useDeleteSubject,
} from '@/hooks'

// ============================================================================
// Inline Form Components
// ============================================================================

interface InlineFormProps {
  onSubmit: (data: Record<string, string | number>) => void
  onCancel: () => void
  isSubmitting: boolean
  placeholder: string
  fields?: { name: string; label: string; type?: string; placeholder?: string }[]
}

function InlineForm({ onSubmit, onCancel, isSubmitting, placeholder, fields }: InlineFormProps) {
  const defaultFields = [
    { name: 'name', label: 'Nombre', type: 'text', placeholder: `Nombre de ${placeholder}` },
    { name: 'code', label: 'Codigo', type: 'text', placeholder: 'Codigo (ej: ING)' },
  ]
  const formFields = fields || defaultFields

  const [formData, setFormData] = useState<Record<string, string>>({})

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    const data: Record<string, string | number> = {}
    formFields.forEach((field) => {
      const value = formData[field.name]?.trim() || ''
      if (field.type === 'number') {
        data[field.name] = parseInt(value) || 0
      } else {
        data[field.name] = field.name === 'code' ? value.toUpperCase() : value
      }
    })
    onSubmit(data)
  }

  const isValid = formFields.every((field) => {
    const value = formData[field.name]?.trim()
    return value && value.length > 0
  })

  return (
    <form onSubmit={handleSubmit} className="p-4 bg-gray-50 rounded-lg border border-dashed border-gray-300">
      <div className="space-y-3">
        {formFields.map((field) => (
          <input
            key={field.name}
            type={field.type || 'text'}
            placeholder={field.placeholder || field.label}
            value={formData[field.name] || ''}
            onChange={(e) =>
              setFormData((prev) => ({
                ...prev,
                [field.name]: field.name === 'code' ? e.target.value.toUpperCase() : e.target.value,
              }))
            }
            className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            autoFocus={field.name === 'name'}
            disabled={isSubmitting}
            min={field.type === 'number' ? 1 : undefined}
          />
        ))}
      </div>
      <div className="flex gap-2 mt-3">
        <Button type="submit" size="sm" disabled={isSubmitting || !isValid}>
          {isSubmitting ? 'Guardando...' : 'Guardar'}
        </Button>
        <Button type="button" variant="outline" size="sm" onClick={onCancel} disabled={isSubmitting}>
          Cancelar
        </Button>
      </div>
    </form>
  )
}

// ============================================================================
// Item Card Components
// ============================================================================

interface SelectableCardProps {
  item: { id: string; name: string; code: string }
  isSelected: boolean
  onSelect: () => void
  onDelete: () => void
  editUrl: string
  icon: React.ReactNode
  isDeleting: boolean
  badge?: React.ReactNode
  showDeleteButton?: boolean
}

const SelectableCard = memo(function SelectableCard({
  item,
  isSelected,
  onSelect,
  onDelete,
  editUrl,
  icon,
  isDeleting,
  badge,
  showDeleteButton = true,
}: SelectableCardProps) {
  const handleDelete = (e: React.MouseEvent) => {
    e.stopPropagation()
    if (window.confirm(`Eliminar "${item.name}"?`)) {
      onDelete()
    }
  }

  const cardClass = isSelected
    ? 'p-3 rounded-lg border-2 cursor-pointer transition-all border-primary-500 bg-primary-50 shadow-md'
    : 'p-3 rounded-lg border-2 cursor-pointer transition-all border-gray-200 bg-white hover:border-gray-300 hover:shadow-sm'

  const iconBgClass = isSelected ? 'bg-primary-100' : 'bg-gray-100'

  return (
    <div onClick={onSelect} className={cardClass}>
      <div className="flex items-start justify-between">
        <div className="flex items-center gap-2">
          <div className={`w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 ${iconBgClass}`}>
            {icon}
          </div>
          <div className="min-w-0">
            <h4 className="font-medium text-gray-900 text-sm truncate">{item.name}</h4>
            <p className="text-xs text-gray-500">{item.code}</p>
          </div>
        </div>
        {isSelected && (
          <ChevronRight className="h-4 w-4 text-primary-500 flex-shrink-0" />
        )}
      </div>

      {badge && <div className="mt-2">{badge}</div>}

      <div className="flex gap-2 mt-2 pt-2 border-t border-gray-100">
        <Link
          to={editUrl}
          onClick={(e) => e.stopPropagation()}
          className="flex items-center gap-1 text-xs text-gray-500 hover:text-primary-600"
        >
          <Edit className="h-3 w-3" />
          Editar
        </Link>
        {showDeleteButton && (
          <button
            onClick={handleDelete}
            disabled={isDeleting}
            className="flex items-center gap-1 text-xs text-gray-500 hover:text-red-600 disabled:opacity-50"
          >
            <Trash2 className="h-3 w-3" />
            {isDeleting ? '...' : 'Eliminar'}
          </button>
        )}
      </div>
    </div>
  )
})

// ============================================================================
// Section Components
// ============================================================================

interface SectionProps {
  title: string
  icon: React.ReactNode
  children: React.ReactNode
  onAdd?: () => void
  addLabel?: string
  isEmpty?: boolean
  emptyMessage?: string
  isLoading?: boolean
  showForm?: boolean
}

function Section({
  title,
  icon,
  children,
  onAdd,
  addLabel,
  isEmpty,
  emptyMessage,
  isLoading,
  showForm,
}: SectionProps) {
  return (
    <Card className="h-full">
      <CardHeader className="pb-2 px-3">
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center gap-2 text-base">
            {icon}
            {title}
          </CardTitle>
          {onAdd && (
            <Button size="sm" variant="outline" onClick={onAdd} className="h-7 text-xs">
              <Plus className="h-3 w-3 mr-1" />
              {addLabel || 'Agregar'}
            </Button>
          )}
        </div>
      </CardHeader>
      <CardContent className="pt-0 px-3 pb-3">
        {isLoading ? (
          <div className="space-y-2">
            {[1, 2].map((i) => (
              <div key={i} className="h-16 bg-gray-100 rounded-lg animate-pulse" />
            ))}
          </div>
        ) : isEmpty && !showForm ? (
          <div className="text-center py-6 text-gray-500">
            <FolderOpen className="h-8 w-8 mx-auto mb-2 text-gray-300" />
            <p className="text-xs">{emptyMessage || 'No hay elementos'}</p>
          </div>
        ) : (
          children
        )}
      </CardContent>
    </Card>
  )
}

// ============================================================================
// Main Component
// ============================================================================

export function AcademicBrowserPage() {
  // Selection state
  const [selectedUniversityId, setSelectedUniversityId] = useState<string | null>(null)
  const [selectedFacultyId, setSelectedFacultyId] = useState<string | null>(null)
  const [selectedCareerId, setSelectedCareerId] = useState<string | null>(null)

  // Inline form state
  const [showFacultyForm, setShowFacultyForm] = useState(false)
  const [showCareerForm, setShowCareerForm] = useState(false)
  const [showSubjectForm, setShowSubjectForm] = useState(false)

  // Data fetching
  const { data: universitiesResponse, isLoading: loadingUniversities } = useUniversities({ size: 100 })
  const { data: faculties, isLoading: loadingFaculties } = useFaculties(selectedUniversityId ?? undefined)
  const { data: careers, isLoading: loadingCareers } = useCareers(
    selectedUniversityId ?? undefined,
    selectedFacultyId ?? undefined
  )
  const { data: subjectsResponse, isLoading: loadingSubjects } = useSubjects(
    selectedCareerId ? { career_id: selectedCareerId, size: 100 } : undefined
  )

  // Mutations
  const createFaculty = useCreateFaculty()
  const deleteFaculty = useDeleteFaculty()
  const createCareer = useCreateCareer()
  const deleteCareer = useDeleteCareer()
  const createSubject = useCreateSubject()
  const deleteSubject = useDeleteSubject()

  // Memoized data
  const universities = useMemo(() => universitiesResponse?.items ?? [], [universitiesResponse])
  const subjects = useMemo(() => subjectsResponse?.items ?? [], [subjectsResponse])

  const selectedUniversity = useMemo(
    () => universities.find((u) => u.id === selectedUniversityId),
    [universities, selectedUniversityId]
  )

  const selectedFaculty = useMemo(
    () => faculties?.find((f) => f.id === selectedFacultyId),
    [faculties, selectedFacultyId]
  )

  const selectedCareer = useMemo(
    () => careers?.find((c) => c.id === selectedCareerId),
    [careers, selectedCareerId]
  )

  // Handlers
  const handleSelectUniversity = (id: string) => {
    setSelectedUniversityId(id)
    setSelectedFacultyId(null)
    setSelectedCareerId(null)
    setShowFacultyForm(false)
    setShowCareerForm(false)
    setShowSubjectForm(false)
  }

  const handleSelectFaculty = (id: string) => {
    setSelectedFacultyId(id)
    setSelectedCareerId(null)
    setShowCareerForm(false)
    setShowSubjectForm(false)
  }

  const handleSelectCareer = (id: string) => {
    setSelectedCareerId(id)
    setShowSubjectForm(false)
  }

  const handleCreateFaculty = (data: Record<string, string | number>) => {
    if (!selectedUniversityId) return
    createFaculty.mutate(
      { universityId: selectedUniversityId, data: { name: data.name as string, code: data.code as string } },
      { onSuccess: () => setShowFacultyForm(false) }
    )
  }

  const handleDeleteFaculty = (facultyId: string) => {
    if (!selectedUniversityId) return
    deleteFaculty.mutate({ universityId: selectedUniversityId, facultyId })
  }

  const handleCreateCareer = (data: Record<string, string | number>) => {
    if (!selectedUniversityId || !selectedFacultyId) return
    createCareer.mutate(
      { universityId: selectedUniversityId, facultyId: selectedFacultyId, data: { name: data.name as string, code: data.code as string } },
      { onSuccess: () => setShowCareerForm(false) }
    )
  }

  const handleDeleteCareer = (careerId: string) => {
    if (!selectedUniversityId || !selectedFacultyId) return
    deleteCareer.mutate({ universityId: selectedUniversityId, facultyId: selectedFacultyId, careerId })
  }

  const handleCreateSubject = (data: Record<string, string | number>) => {
    if (!selectedCareerId) return
    createSubject.mutate(
      {
        name: data.name as string,
        code: data.code as string,
        career_id: selectedCareerId,
        num_units: (data.num_units as number) || 8,
      },
      { onSuccess: () => setShowSubjectForm(false) }
    )
  }

  const handleDeleteSubject = (subjectId: string) => {
    deleteSubject.mutate(subjectId)
  }

  // Loading state
  if (loadingUniversities) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Gestionar Estructura Academica</h1>
          <p className="text-gray-500 mt-1">Selecciona una universidad para ver sus facultades, carreras y materias</p>
        </div>
        <SubjectListSkeleton />
      </div>
    )
  }

  const breadcrumb = selectedCareer
    ? `${selectedUniversity?.name} - ${selectedFaculty?.name} - ${selectedCareer.name}`
    : selectedFaculty
    ? `${selectedUniversity?.name} - ${selectedFaculty.name}`
    : selectedUniversity
    ? selectedUniversity.name
    : 'Selecciona una universidad para comenzar'

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Gestionar Estructura Academica</h1>
          <p className="text-gray-500 mt-1 text-sm">{breadcrumb}</p>
        </div>
        <Link to="/universities/new">
          <Button size="sm">
            <Plus className="h-4 w-4 mr-2" />
            Nueva Universidad
          </Button>
        </Link>
      </div>

      {/* Four Column Layout */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
        {/* Universities Column */}
        <Section
          title="Universidades"
          icon={<Building2 className="h-4 w-4 text-primary-600" />}
          isEmpty={universities.length === 0}
          emptyMessage="No hay universidades creadas"
        >
          <div className="space-y-2 max-h-[55vh] overflow-y-auto pr-1">
            {universities.map((university) => (
              <SelectableCard
                key={university.id}
                item={university}
                isSelected={selectedUniversityId === university.id}
                onSelect={() => handleSelectUniversity(university.id)}
                onDelete={() => {}}
                editUrl={`/universities/${university.id}/edit`}
                icon={<Building2 className="h-4 w-4 text-primary-600" />}
                isDeleting={false}
                showDeleteButton={false}
                badge={
                  university.is_active ? (
                    <Badge variant="success">Activa</Badge>
                  ) : (
                    <Badge>Inactiva</Badge>
                  )
                }
              />
            ))}
          </div>
        </Section>

        {/* Faculties Column */}
        <Section
          title="Facultades"
          icon={<GraduationCap className="h-4 w-4 text-amber-600" />}
          onAdd={selectedUniversityId ? () => setShowFacultyForm(true) : undefined}
          addLabel="Nueva"
          isEmpty={!selectedUniversityId || (!loadingFaculties && (!faculties || faculties.length === 0))}
          emptyMessage={
            !selectedUniversityId
              ? 'Selecciona una universidad'
              : 'No hay facultades. Crea la primera.'
          }
          isLoading={loadingFaculties && !!selectedUniversityId}
          showForm={showFacultyForm}
        >
          <div className="space-y-2 max-h-[55vh] overflow-y-auto pr-1">
            {showFacultyForm && (
              <InlineForm
                onSubmit={handleCreateFaculty}
                onCancel={() => setShowFacultyForm(false)}
                isSubmitting={createFaculty.isPending}
                placeholder="la facultad"
              />
            )}
            {faculties?.map((faculty) => (
              <SelectableCard
                key={faculty.id}
                item={faculty}
                isSelected={selectedFacultyId === faculty.id}
                onSelect={() => handleSelectFaculty(faculty.id)}
                onDelete={() => handleDeleteFaculty(faculty.id)}
                editUrl={`/universities/${selectedUniversityId}/faculties/${faculty.id}/edit`}
                icon={<GraduationCap className="h-4 w-4 text-amber-600" />}
                isDeleting={deleteFaculty.isPending && deleteFaculty.variables?.facultyId === faculty.id}
              />
            ))}
          </div>
        </Section>

        {/* Careers Column */}
        <Section
          title="Carreras"
          icon={<BookOpen className="h-4 w-4 text-green-600" />}
          onAdd={selectedFacultyId ? () => setShowCareerForm(true) : undefined}
          addLabel="Nueva"
          isEmpty={!selectedFacultyId || (!loadingCareers && (!careers || careers.length === 0))}
          emptyMessage={
            !selectedFacultyId
              ? 'Selecciona una facultad'
              : 'No hay carreras. Crea la primera.'
          }
          isLoading={loadingCareers && !!selectedFacultyId}
          showForm={showCareerForm}
        >
          <div className="space-y-2 max-h-[55vh] overflow-y-auto pr-1">
            {showCareerForm && (
              <InlineForm
                onSubmit={handleCreateCareer}
                onCancel={() => setShowCareerForm(false)}
                isSubmitting={createCareer.isPending}
                placeholder="la carrera"
              />
            )}
            {careers?.map((career) => (
              <SelectableCard
                key={career.id}
                item={career}
                isSelected={selectedCareerId === career.id}
                onSelect={() => handleSelectCareer(career.id)}
                onDelete={() => handleDeleteCareer(career.id)}
                editUrl={`/universities/${selectedUniversityId}/faculties/${selectedFacultyId}/careers/${career.id}/edit`}
                icon={<BookOpen className="h-4 w-4 text-green-600" />}
                isDeleting={deleteCareer.isPending && deleteCareer.variables?.careerId === career.id}
                badge={
                  <span className="text-xs text-gray-500">{career.subjects_count || 0} materias</span>
                }
              />
            ))}
          </div>
        </Section>

        {/* Subjects Column */}
        <Section
          title="Materias"
          icon={<FileText className="h-4 w-4 text-purple-600" />}
          onAdd={selectedCareerId ? () => setShowSubjectForm(true) : undefined}
          addLabel="Nueva"
          isEmpty={!selectedCareerId || (!loadingSubjects && subjects.length === 0)}
          emptyMessage={
            !selectedCareerId
              ? 'Selecciona una carrera'
              : 'No hay materias. Crea la primera.'
          }
          isLoading={loadingSubjects && !!selectedCareerId}
          showForm={showSubjectForm}
        >
          <div className="space-y-2 max-h-[55vh] overflow-y-auto pr-1">
            {showSubjectForm && (
              <InlineForm
                onSubmit={handleCreateSubject}
                onCancel={() => setShowSubjectForm(false)}
                isSubmitting={createSubject.isPending}
                placeholder="la materia"
                fields={[
                  { name: 'name', label: 'Nombre', type: 'text', placeholder: 'Nombre de la materia' },
                  { name: 'code', label: 'Codigo', type: 'text', placeholder: 'Codigo (ej: MAT101)' },
                  { name: 'num_units', label: 'Unidades', type: 'number', placeholder: 'Cantidad de unidades (1-20)' },
                ]}
              />
            )}
            {subjects.map((subject) => (
              <div
                key={subject.id}
                className="p-3 rounded-lg border border-gray-200 bg-white hover:border-gray-300 hover:shadow-sm transition-all"
              >
                <div className="flex items-start gap-2">
                  <div className="w-8 h-8 bg-purple-100 rounded-lg flex items-center justify-center flex-shrink-0">
                    <FileText className="h-4 w-4 text-purple-600" />
                  </div>
                  <div className="min-w-0 flex-1">
                    <h4 className="font-medium text-gray-900 text-sm truncate">{subject.name}</h4>
                    <p className="text-xs text-gray-500">{subject.code}</p>
                  </div>
                </div>

                <div className="mt-2 flex flex-wrap gap-1">
                  <Badge variant="primary">{subject.num_units} unidades</Badge>
                  <Badge
                    variant={
                      subject.status === 'completed'
                        ? 'success'
                        : subject.status === 'in_progress'
                        ? 'warning'
                        : 'default'
                    }
                  >
                    {subject.status === 'draft'
                      ? 'Borrador'
                      : subject.status === 'in_progress'
                      ? 'En progreso'
                      : subject.status === 'completed'
                      ? 'Listo'
                      : subject.status}
                  </Badge>
                </div>

                <div className="flex gap-2 mt-2 pt-2 border-t border-gray-100">
                  <Link
                    to={`/subjects/${subject.id}`}
                    className="flex items-center gap-1 text-xs text-primary-600 hover:text-primary-700"
                  >
                    Ver
                  </Link>
                  <Link
                    to={`/subjects/${subject.id}/edit`}
                    className="flex items-center gap-1 text-xs text-gray-500 hover:text-primary-600"
                  >
                    <Edit className="h-3 w-3" />
                    Editar
                  </Link>
                  <button
                    onClick={() => {
                      if (window.confirm(`Eliminar "${subject.name}"?`)) {
                        handleDeleteSubject(subject.id)
                      }
                    }}
                    disabled={deleteSubject.isPending}
                    className="flex items-center gap-1 text-xs text-gray-500 hover:text-red-600 disabled:opacity-50"
                  >
                    <Trash2 className="h-3 w-3" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </Section>
      </div>

      {/* Quick Stats */}
      {selectedUniversity && (
        <Card>
          <CardContent className="py-3">
            <div className="flex flex-wrap items-center gap-4 text-sm text-gray-600">
              <div className="flex items-center gap-2">
                <Building2 className="h-4 w-4 text-primary-500" />
                <span className="font-medium">{selectedUniversity.name}</span>
              </div>
              <div className="flex items-center gap-2">
                <GraduationCap className="h-4 w-4 text-amber-500" />
                <span>{faculties?.length || 0} facultades</span>
              </div>
              {selectedFaculty && (
                <div className="flex items-center gap-2">
                  <BookOpen className="h-4 w-4 text-green-500" />
                  <span>{careers?.length || 0} carreras</span>
                </div>
              )}
              {selectedCareer && (
                <div className="flex items-center gap-2">
                  <FileText className="h-4 w-4 text-purple-500" />
                  <span>{subjects.length} materias</span>
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
