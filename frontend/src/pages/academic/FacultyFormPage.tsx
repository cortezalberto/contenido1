/**
 * Faculty Form Page
 * Create and edit faculty form
 */

import { useEffect } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { ArrowLeft, Loader2 } from 'lucide-react'
import { Button, Card, CardContent, CardHeader, CardTitle, Input } from '@/components/ui'
import { useUniversity, useFaculty, useCreateFaculty, useUpdateFaculty } from '@/hooks'

// ============================================================================
// Validation Schema
// ============================================================================

const facultySchema = z.object({
  name: z.string().min(3, 'El nombre debe tener al menos 3 caracteres'),
  code: z
    .string()
    .min(2, 'El codigo debe tener al menos 2 caracteres')
    .transform((val) => val.toUpperCase()),
})

type FacultyFormData = z.infer<typeof facultySchema>

// ============================================================================
// Main Component
// ============================================================================

export function FacultyFormPage() {
  const { universityId, facultyId } = useParams<{ universityId: string; facultyId: string }>()
  const navigate = useNavigate()
  const isEditing = Boolean(facultyId)

  // Hooks
  const { data: university, isLoading: isLoadingUniversity } = useUniversity(universityId)
  const { data: faculty, isLoading: isLoadingFaculty } = useFaculty(universityId, facultyId)
  const createFaculty = useCreateFaculty()
  const updateFaculty = useUpdateFaculty()

  // Form
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<FacultyFormData>({
    resolver: zodResolver(facultySchema),
  })

  // Load faculty data for editing
  useEffect(() => {
    if (faculty) {
      reset({
        name: faculty.name,
        code: faculty.code,
      })
    }
  }, [faculty, reset])

  // Submit handler
  async function onSubmit(data: FacultyFormData) {
    try {
      if (isEditing) {
        await updateFaculty.mutateAsync({
          universityId: universityId!,
          facultyId: facultyId!,
          data,
        })
        navigate(`/universities/${universityId}/faculties/${facultyId}`)
      } else {
        const newFaculty = await createFaculty.mutateAsync({
          universityId: universityId!,
          data,
        })
        navigate(`/universities/${universityId}/faculties/${newFaculty.id}`)
      }
    } catch (error) {
      // Error handling is done in the hook
      console.error('Error saving faculty:', error)
    }
  }

  // Loading state
  if ((isLoadingUniversity || isLoadingFaculty) && isEditing) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="h-8 w-8 animate-spin text-primary-600" />
      </div>
    )
  }

  return (
    <div className="space-y-6 max-w-3xl mx-auto">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-sm text-gray-500">
        <Link to="/universities" className="hover:text-gray-700">
          Universidades
        </Link>
        <span>/</span>
        <Link to={`/universities/${universityId}`} className="hover:text-gray-700">
          {university?.name || 'Universidad'}
        </Link>
        {isEditing && faculty && (
          <>
            <span>/</span>
            <Link
              to={`/universities/${universityId}/faculties/${facultyId}`}
              className="hover:text-gray-700"
            >
              {faculty.name}
            </Link>
          </>
        )}
        <span>/</span>
        <span className="text-gray-900">{isEditing ? 'Editar' : 'Nueva'}</span>
      </div>

      {/* Header */}
      <div className="flex items-center gap-4">
        <Link
          to={
            isEditing
              ? `/universities/${universityId}/faculties/${facultyId}`
              : `/universities/${universityId}`
          }
          className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            {isEditing ? 'Editar Facultad' : 'Nueva Facultad'}
          </h1>
          <p className="text-gray-500 mt-1">
            {isEditing
              ? 'Actualiza la informacion de la facultad'
              : 'Completa la informacion para crear una nueva facultad'}
          </p>
        </div>
      </div>

      {/* Form */}
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Informacion Basica</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-500">Universidad</p>
              <p className="font-medium text-gray-900">{university?.name}</p>
              <p className="text-sm text-gray-500">{university?.code}</p>
            </div>

            <Input
              {...register('name')}
              label="Nombre de la Facultad"
              placeholder="Ej: Facultad de Informatica"
              error={errors.name?.message}
            />
            <Input
              {...register('code')}
              label="Codigo"
              placeholder="Ej: INFO"
              error={errors.code?.message}
              helperText="El codigo se convertira automaticamente a mayusculas"
            />
          </CardContent>
        </Card>

        {/* Actions */}
        <div className="flex justify-end gap-4">
          <Link
            to={
              isEditing
                ? `/universities/${universityId}/faculties/${facultyId}`
                : `/universities/${universityId}`
            }
          >
            <Button type="button" variant="secondary">
              Cancelar
            </Button>
          </Link>
          <Button
            type="submit"
            isLoading={isSubmitting || createFaculty.isPending || updateFaculty.isPending}
          >
            {isEditing ? 'Guardar Cambios' : 'Crear Facultad'}
          </Button>
        </div>
      </form>
    </div>
  )
}