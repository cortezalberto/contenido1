/**
 * Subject Detail Page
 * Displays subject details, units, and content generation actions
 * Refactored to use React Query hooks instead of manual useState/useEffect
 */

import { useParams, Link } from 'react-router-dom'
import {
  ArrowLeft,
  Edit,
  Play,
  FileText,
  HelpCircle,
  Plus,
  GripVertical,
  MoreVertical,
  Loader2,
} from 'lucide-react'
import {
  Button,
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  SubjectStatusBadge,
  UnitStatusIcon,
} from '@/components/ui'
import { SubjectDetailSkeleton } from '@/components/ui/skeleton'
import {
  useSubject,
  useSubjectUnits,
  useGenerateContent,
  useGenerateAllContent,
  useGenerateAllQuestions,
} from '@/hooks'

// ============================================================================
// Main Component
// ============================================================================

export function SubjectDetailPage() {
  const { id } = useParams<{ id: string }>()

  // React Query hooks for data fetching
  const {
    data: subject,
    isLoading: isLoadingSubject,
    isError: isSubjectError,
  } = useSubject(id)

  const {
    data: units = [],
    isLoading: isLoadingUnits,
  } = useSubjectUnits(id)

  // Mutation hooks for content generation
  const generateContent = useGenerateContent()
  const generateAllContent = useGenerateAllContent()
  const generateAllQuestions = useGenerateAllQuestions()

  // Loading state
  const isLoading = isLoadingSubject || isLoadingUnits

  if (isLoading) {
    return <SubjectDetailSkeleton />
  }

  if (isSubjectError || !subject) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">Materia no encontrada</p>
        <Link to="/subjects" className="text-primary-600 hover:underline">
          Volver a materias
        </Link>
      </div>
    )
  }

  // Handler for generating content for all units
  const handleGenerateAllContent = () => {
    if (!id) return
    generateAllContent.mutate(id)
  }

  // Handler for generating questions for all units
  const handleGenerateAllQuestions = () => {
    if (!id) return
    generateAllQuestions.mutate({ subjectId: id })
  }

  // Handler for generating content for a single unit
  const handleGenerateUnitContent = (unitId: string) => {
    generateContent.mutate({ unitId })
  }

  // Calculate progress stats
  const completedUnits = units.filter((u) => u.status === 'completed').length
  const progressPercent = units.length > 0
    ? (completedUnits / units.length) * 100
    : 0

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link
          to="/subjects"
          className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
          aria-label="Volver a materias"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div className="flex-1">
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold text-gray-900">{subject.name}</h1>
            <SubjectStatusBadge status={subject.status} />
          </div>
          <p className="text-gray-500 mt-1">
            {subject.code} • Semestre {subject.semester} • {subject.num_units} unidades
          </p>
        </div>
        <Link to={`/subjects/${id}/edit`}>
          <Button variant="outline">
            <Edit className="h-4 w-4 mr-2" />
            Editar
          </Button>
        </Link>
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Units List - Left Column */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle>Unidades ({units.length})</CardTitle>
              <Link to={`/subjects/${id}/units/new`}>
                <Button size="sm">
                  <Plus className="h-4 w-4 mr-2" />
                  Agregar Unidad
                </Button>
              </Link>
            </CardHeader>
            <CardContent>
              {units.length > 0 ? (
                <div className="space-y-3">
                  {units.map((unit) => (
                    <div
                      key={unit.id}
                      className="flex items-center gap-4 p-4 rounded-lg border border-gray-200 hover:border-gray-300 transition-colors"
                    >
                      <GripVertical className="h-5 w-5 text-gray-400 cursor-grab" />
                      <UnitStatusIcon status={unit.status} />
                      <div className="flex-1">
                        <div className="flex items-center gap-2">
                          <span className="text-sm font-medium text-gray-500">
                            Unidad {unit.number}
                          </span>
                        </div>
                        <h4 className="font-medium text-gray-900">{unit.title}</h4>
                        {unit.description && (
                          <p className="text-sm text-gray-500 mt-1 line-clamp-2">
                            {unit.description}
                          </p>
                        )}
                      </div>
                      <div className="flex items-center gap-2">
                        {unit.status === 'pending' && (
                          <Button
                            size="sm"
                            variant="ghost"
                            onClick={() => handleGenerateUnitContent(unit.id)}
                            disabled={generateContent.isPending}
                            aria-label={`Generar contenido para ${unit.title}`}
                          >
                            {generateContent.isPending && generateContent.variables?.unitId === unit.id ? (
                              <Loader2 className="h-4 w-4 animate-spin" />
                            ) : (
                              <Play className="h-4 w-4" />
                            )}
                          </Button>
                        )}
                        {unit.content && (
                          <Link to={`/contents/${unit.id}`}>
                            <Button size="sm" variant="ghost" aria-label="Ver contenido">
                              <FileText className="h-4 w-4" />
                            </Button>
                          </Link>
                        )}
                        <div className="relative group">
                          <button
                            className="p-2 rounded hover:bg-gray-100"
                            aria-label="Más opciones"
                          >
                            <MoreVertical className="h-4 w-4 text-gray-400" />
                          </button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8">
                  <p className="text-gray-500 mb-4">No hay unidades definidas</p>
                  <Link to={`/subjects/${id}/units/new`}>
                    <Button>
                      <Plus className="h-4 w-4 mr-2" />
                      Crear Primera Unidad
                    </Button>
                  </Link>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Sidebar - Right Column */}
        <div className="space-y-6">
          {/* Actions Card */}
          <Card>
            <CardHeader>
              <CardTitle>Acciones</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Button
                className="w-full justify-start"
                onClick={handleGenerateAllContent}
                disabled={generateAllContent.isPending || units.length === 0}
              >
                {generateAllContent.isPending ? (
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                ) : (
                  <FileText className="h-4 w-4 mr-2" />
                )}
                Generar Todo el Contenido
              </Button>
              <Button
                className="w-full justify-start"
                variant="secondary"
                onClick={handleGenerateAllQuestions}
                disabled={generateAllQuestions.isPending || units.length === 0}
              >
                {generateAllQuestions.isPending ? (
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                ) : (
                  <HelpCircle className="h-4 w-4 mr-2" />
                )}
                Generar Todas las Preguntas
              </Button>
            </CardContent>
          </Card>

          {/* Master Prompt Card */}
          <Card>
            <CardHeader>
              <CardTitle>Master Prompt</CardTitle>
            </CardHeader>
            <CardContent>
              {subject.master_prompt ? (
                <div className="bg-gray-50 rounded-lg p-4">
                  <p className="text-sm text-gray-700 whitespace-pre-wrap line-clamp-6">
                    {subject.master_prompt}
                  </p>
                  <Link
                    to={`/subjects/${id}/edit`}
                    className="text-sm text-primary-600 hover:underline mt-2 inline-block"
                  >
                    Editar prompt
                  </Link>
                </div>
              ) : (
                <div className="text-center py-4">
                  <p className="text-sm text-gray-500 mb-2">
                    No hay master prompt configurado
                  </p>
                  <Link to={`/subjects/${id}/edit`}>
                    <Button size="sm" variant="outline">
                      Configurar Prompt
                    </Button>
                  </Link>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Statistics Card */}
          <Card>
            <CardHeader>
              <CardTitle>Estadísticas</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="flex justify-between">
                  <span className="text-gray-500">Unidades</span>
                  <span className="font-medium">{units.length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Contenido generado</span>
                  <span className="font-medium">
                    {completedUnits} / {units.length}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Preguntas generadas</span>
                  <span className="font-medium">0 / {units.length}</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2.5 mt-2">
                  <div
                    className="bg-primary-600 h-2.5 rounded-full transition-all duration-300"
                    style={{ width: `${progressPercent}%` }}
                    role="progressbar"
                    aria-valuenow={progressPercent}
                    aria-valuemin={0}
                    aria-valuemax={100}
                  />
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}