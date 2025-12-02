/**
 * University Form Page
 * Create and edit university form
 */

import { useEffect } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { ArrowLeft, Loader2 } from 'lucide-react'
import { Button, Card, CardContent, CardHeader, CardTitle, Input } from '@/components/ui'
import { useUniversity, useCreateUniversity, useUpdateUniversity } from '@/hooks'

// ============================================================================
// Validation Schema
// ============================================================================

const universitySchema = z.object({
  name: z.string().min(3, 'El nombre debe tener al menos 3 caracteres'),
  code: z
    .string()
    .min(2, 'El codigo debe tener al menos 2 caracteres')
    .transform((val) => val.toUpperCase()),
})

type UniversityFormData = z.infer<typeof universitySchema>

// ============================================================================
// Main Component
// ============================================================================

export function UniversityFormPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const isEditing = Boolean(id)

  // Hooks
  const { data: university, isLoading: isLoadingUniversity } = useUniversity(id)
  const createUniversity = useCreateUniversity()
  const updateUniversity = useUpdateUniversity()

  // Form
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<UniversityFormData>({
    resolver: zodResolver(universitySchema),
  })

  // Load university data for editing
  useEffect(() => {
    if (university) {
      reset({
        name: university.name,
        code: university.code,
      })
    }
  }, [university, reset])

  // Submit handler
  async function onSubmit(data: UniversityFormData) {
    try {
      if (isEditing) {
        await updateUniversity.mutateAsync({
          id: id!,
          data,
        })
        navigate(`/universities/${id}`)
      } else {
        const newUniversity = await createUniversity.mutateAsync(data)
        navigate(`/universities/${newUniversity.id}`)
      }
    } catch (error) {
      // Error handling is done in the hook
      console.error('Error saving university:', error)
    }
  }

  // Loading state
  if (isLoadingUniversity && isEditing) {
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
        {isEditing && university && (
          <>
            <span>/</span>
            <Link to={`/universities/${id}`} className="hover:text-gray-700">
              {university.name}
            </Link>
          </>
        )}
        <span>/</span>
        <span className="text-gray-900">{isEditing ? 'Editar' : 'Nueva'}</span>
      </div>

      {/* Header */}
      <div className="flex items-center gap-4">
        <Link
          to={isEditing ? `/universities/${id}` : '/universities'}
          className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            {isEditing ? 'Editar Universidad' : 'Nueva Universidad'}
          </h1>
          <p className="text-gray-500 mt-1">
            {isEditing
              ? 'Actualiza la informacion de la universidad'
              : 'Completa la informacion para crear una nueva universidad'}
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
            <Input
              {...register('name')}
              label="Nombre de la Universidad"
              placeholder="Ej: Universidad Nacional de La Plata"
              error={errors.name?.message}
            />
            <Input
              {...register('code')}
              label="Codigo"
              placeholder="Ej: UNLP"
              error={errors.code?.message}
              helperText="El codigo se convertira automaticamente a mayusculas"
            />
          </CardContent>
        </Card>

        {/* Actions */}
        <div className="flex justify-end gap-4">
          <Link to={isEditing ? `/universities/${id}` : '/universities'}>
            <Button type="button" variant="secondary">
              Cancelar
            </Button>
          </Link>
          <Button
            type="submit"
            isLoading={isSubmitting || createUniversity.isPending || updateUniversity.isPending}
          >
            {isEditing ? 'Guardar Cambios' : 'Crear Universidad'}
          </Button>
        </div>
      </form>
    </div>
  )
}