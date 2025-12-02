import { useEffect, useState, useCallback } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { ArrowLeft, Loader2 } from 'lucide-react'
import { toast } from 'sonner'
import { Button, Card, CardContent, CardHeader, CardTitle, Input } from '@/components/ui'
import { subjectService } from '@/services/subjectService'
import { academicService } from '@/services/academicService'
import type { Career } from '@/types'

const subjectSchema = z.object({
  name: z.string().min(3, 'El nombre debe tener al menos 3 caracteres'),
  code: z.string().min(2, 'El codigo debe tener al menos 2 caracteres'),
  career_id: z.string().min(1, 'Selecciona una carrera'),
  semester: z.coerce.number().min(1).max(12),
  num_units: z.coerce.number().min(1).max(20),
  master_prompt: z.string().optional(),
})

type SubjectFormData = z.infer<typeof subjectSchema>

export function SubjectFormPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const isEditing = Boolean(id)

  const [loading, setLoading] = useState(false)
  const [loadingData, setLoadingData] = useState(true)
  const [careers, setCareers] = useState<Career[]>([])

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<SubjectFormData>({
    resolver: zodResolver(subjectSchema),
    defaultValues: {
      semester: 1,
      num_units: 8,
    },
  })

  // Load careers data
  const loadCareers = useCallback(async () => {
    try {
      const response = await academicService.getAllCareers({ size: 100, is_active: true })
      setCareers(response.items)
    } catch (error) {
      console.error('Error loading careers:', error)
      toast.error('Error al cargar las carreras')
    }
  }, [])

  // Load subject data for editing
  const loadSubject = useCallback(async (subjectId: string) => {
    try {
      const subject = await subjectService.getSubject(subjectId)
      reset({
        name: subject.name,
        code: subject.code,
        career_id: subject.career_id,
        semester: subject.semester,
        num_units: subject.num_units,
        master_prompt: subject.master_prompt || '',
      })
    } catch (error) {
      console.error('Error loading subject:', error)
      toast.error('Error al cargar la materia')
    }
  }, [reset])

  // Initial data loading effect
  useEffect(() => {
    async function loadInitialData() {
      setLoadingData(true)
      await loadCareers()
      if (id) {
        await loadSubject(id)
      }
      setLoadingData(false)
    }
    loadInitialData()
  }, [id, loadCareers, loadSubject])

  async function onSubmit(data: SubjectFormData) {
    try {
      setLoading(true)
      if (isEditing) {
        await subjectService.updateSubject(id!, data)
        toast.success('Materia actualizada correctamente')
      } else {
        const subject = await subjectService.createSubject(data)
        toast.success('Materia creada correctamente')
        navigate(`/subjects/${subject.id}`)
        return
      }
      navigate(`/subjects/${id}`)
    } catch (error) {
      console.error('Error saving subject:', error)
      toast.error('Error al guardar la materia')
    } finally {
      setLoading(false)
    }
  }

  if (loadingData) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="h-8 w-8 animate-spin text-primary-600" />
      </div>
    )
  }

  return (
    <div className="space-y-6 max-w-3xl mx-auto">
      <div className="flex items-center gap-4">
        <Link
          to={isEditing ? `/subjects/${id}` : '/subjects'}
          className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
        >
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            {isEditing ? 'Editar Materia' : 'Nueva Materia'}
          </h1>
          <p className="text-gray-500 mt-1">
            {isEditing
              ? 'Actualiza la información de la materia'
              : 'Completa la información para crear una nueva materia'}
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle>Información Básica</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input
                {...register('name')}
                label="Nombre de la Materia"
                placeholder="Ej: Programación Orientada a Objetos"
                error={errors.name?.message}
              />
              <Input
                {...register('code')}
                label="Código"
                placeholder="Ej: POO-101"
                error={errors.code?.message}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Carrera
              </label>
              <select
                {...register('career_id')}
                className="w-full rounded-lg border border-gray-300 px-4 py-2 focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
              >
                <option value="">Selecciona una carrera</option>
                {careers.map((career) => (
                  <option key={career.id} value={career.id}>
                    {career.name}
                  </option>
                ))}
              </select>
              {errors.career_id && (
                <p className="mt-1 text-sm text-red-600">{errors.career_id.message}</p>
              )}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input
                {...register('semester')}
                type="number"
                label="Semestre"
                min={1}
                max={12}
                error={errors.semester?.message}
              />
              <Input
                {...register('num_units')}
                type="number"
                label="Número de Unidades"
                min={1}
                max={20}
                error={errors.num_units?.message}
              />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Master Prompt</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-gray-500 mb-4">
              El master prompt define el contexto y estilo para la generación de contenido
              de todas las unidades de esta materia.
            </p>
            <textarea
              {...register('master_prompt')}
              rows={8}
              className="w-full rounded-lg border border-gray-300 px-4 py-2 focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
              placeholder="Ej: Esta materia es parte del programa de Ingeniería en Sistemas. El contenido debe ser técnico pero accesible, con ejemplos prácticos en Python y Java. Enfocarse en conceptos de diseño de software, patrones y buenas prácticas..."
            />
          </CardContent>
        </Card>

        <div className="flex justify-end gap-4">
          <Link to={isEditing ? `/subjects/${id}` : '/subjects'}>
            <Button type="button" variant="secondary">
              Cancelar
            </Button>
          </Link>
          <Button type="submit" isLoading={isSubmitting || loading}>
            {isEditing ? 'Guardar Cambios' : 'Crear Materia'}
          </Button>
        </div>
      </form>
    </div>
  )
}