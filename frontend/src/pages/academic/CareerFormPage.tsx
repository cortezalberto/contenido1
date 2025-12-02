/**
 * Career Form Page
 * Create and edit career form
 */

import { useEffect } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { ArrowLeft, Loader2 } from 'lucide-react'
import { Button, Card, CardContent, CardHeader, CardTitle, Input } from '@/components/ui'
import {
  useUniversity,
  useFaculty,
  useCareer,
  useCreateCareer,
  useUpdateCareer,
} from '@/hooks'

// ============================================================================
// Validation Schema
// ============================================================================

const careerSchema = z.object({
  name: z.string().min(3, 'El nombre debe tener al menos 3 caracteres'),
  code: z
    .string()
    .min(2, 'El codigo debe tener al menos 2 caracteres')
    .transform((val) => val.toUpperCase()),
  duration_years: z.coerce
    .number()
    .min(1, 'Minimo 1 ano')
    .max(10, 'Maximo 10 anos')
    .optional(),
  description: z.string().optional(),
})

type CareerFormData = z.infer<typeof careerSchema>

// ============================================================================
// Main Component
// ============================================================================

export function CareerFormPage() {
  const { universityId, facultyId, careerId } = useParams<{
    universityId: string
    facultyId: string
    careerId: string
  }>()
  const navigate = useNavigate()
  const isEditing = Boolean(careerId)

  // Hooks
  const { data: university, isLoading: isLoadingUniversity } = useUniversity(universityId)
  const { data: faculty, isLoading: isLoadingFaculty } = useFaculty(universityId, facultyId)
  const { data: career, isLoading: isLoadingCareer } = useCareer(universityId, facultyId, careerId)
  const createCareer = useCreateCareer()
  const updateCareer = useUpdateCareer()

  // Form
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<CareerFormData>({
    resolver: zodResolver(careerSchema),
  })

  // Load career data for editing
  useEffect(() => {
    if (career) {
      reset({
        name: career.name,
        code: career.code,
        duration_years: career.duration_years || undefined,
        description: career.description || undefined,
      })
    }
  }, [career, reset])

  // Submit handler
  async function onSubmit(data: CareerFormData) {
    try {
      if (isEditing) {
        await updateCareer.mutateAsync({
          universityId: universityId!,
          facultyId: facultyId!,
          careerId: careerId!,
          data,
        })
        navigate(`/universities/${universityId}/faculties/${facultyId}/careers/${careerId}`)
      } else {
        const newCareer = await createCareer.mutateAsync({
          universityId: universityId!,
          facultyId: facultyId!,
          data,
        })
        navigate(`/universities/${universityId}/faculties/${facultyId}/careers/${newCareer.id}`)
      }
    } catch (error) {
      // Error handling is done in the hook
      console.error('Error saving career:', error)
    }
  }

  // Loading state
  if ((isLoadingUniversity || isLoadingFaculty || isLoadingCareer) && isEditing) {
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
        <span>/</span>
        <Link
          to={`/universities/${universityId}/faculties/${facultyId}`}
          className="hover:text-gray-700"
        >
          {faculty?.name || 'Facultad'}
        </Link>
        {isEditing && career && (
          <>
            <span>/</span>
            <Link
              to={`/universities/${universityId}/faculties/${facultyId}/careers/${careerId}`}
              className="hover:text-gray-700"
            >
              {career.name}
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
              ? `/universities/${universityId}/faculties/${facultyId}/careers/${careerId}`
              : `/universities/${universityId}/faculties/${facultyId}`
          }
          className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            {isEditing ? 'Editar Carrera' : 'Nueva Carrera'}
          </h1>
          <p className="text-gray-500 mt-1">
            {isEditing
              ? 'Actualiza la informacion de la carrera'
              : 'Completa la informacion para crear una nueva carrera'}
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
            <div className="p-4 bg-gray-50 rounded-lg space-y-2">
              <div>
                <p className="text-sm text-gray-500">Universidad</p>
                <p className="font-medium text-gray-900">{university?.name}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Facultad</p>
                <p className="font-medium text-gray-900">{faculty?.name}</p>
              </div>
            </div>

            <Input
              {...register('name')}
              label="Nombre de la Carrera"
              placeholder="Ej: Licenciatura en Sistemas"
              error={errors.name?.message}
            />
            <Input
              {...register('code')}
              label="Codigo"
              placeholder="Ej: LSIST"
              error={errors.code?.message}
              helperText="El codigo se convertira automaticamente a mayusculas"
            />

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <Input
                {...register('duration_years')}
                type="number"
                label="Duracion (anos)"
                placeholder="Ej: 5"
                error={errors.duration_years?.message}
                min={1}
                max={10}
              />
              <div></div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Descripcion (opcional)
              </label>
              <textarea
                {...register('description')}
                placeholder="Describe brevemente la carrera..."
                rows={3}
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              />
            </div>
          </CardContent>
        </Card>

        {/* Actions */}
        <div className="flex justify-end gap-4">
          <Link
            to={
              isEditing
                ? `/universities/${universityId}/faculties/${facultyId}/careers/${careerId}`
                : `/universities/${universityId}/faculties/${facultyId}`
            }
          >
            <Button type="button" variant="secondary">
              Cancelar
            </Button>
          </Link>
          <Button
            type="submit"
            isLoading={isSubmitting || createCareer.isPending || updateCareer.isPending}
          >
            {isEditing ? 'Guardar Cambios' : 'Crear Carrera'}
          </Button>
        </div>
      </form>
    </div>
  )
}