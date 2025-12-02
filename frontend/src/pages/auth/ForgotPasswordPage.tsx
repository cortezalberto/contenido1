/**
 * Forgot Password Page
 * Allows users to request a password reset email
 */

import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Mail, ArrowLeft, CheckCircle } from 'lucide-react'
import { toast } from 'sonner'
import { Button, Input, Card, CardContent, CardHeader, CardTitle } from '@/components/ui'
import { authService } from '@/services/authService'


// ============================================================================
// Schema
// ============================================================================

const forgotPasswordSchema = z.object({
  email: z.string().email('Ingresa un email valido'),
})

type ForgotPasswordFormData = z.infer<typeof forgotPasswordSchema>

// ============================================================================
// Component
// ============================================================================

export function ForgotPasswordPage() {
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isSuccess, setIsSuccess] = useState(false)
  const [submittedEmail, setSubmittedEmail] = useState('')

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ForgotPasswordFormData>({
    resolver: zodResolver(forgotPasswordSchema),
  })

  const onSubmit = async (data: ForgotPasswordFormData) => {
    setIsSubmitting(true)
    try {
      await authService.requestPasswordReset(data.email)
      setSubmittedEmail(data.email)
      setIsSuccess(true)
      toast.success('Instrucciones enviadas a tu email')
    } catch (error) {
      // Don't reveal if email exists or not for security
      // Still show success message
      setSubmittedEmail(data.email)
      setIsSuccess(true)
    } finally {
      setIsSubmitting(false)
    }
  }

  // Success state
  if (isSuccess) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <div className="mx-auto w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mb-4">
              <CheckCircle className="h-6 w-6 text-green-600" />
            </div>
            <CardTitle className="text-xl">Revisa tu email</CardTitle>
          </CardHeader>
          <CardContent className="text-center space-y-4">
            <p className="text-gray-600">
              Si existe una cuenta asociada a{' '}
              <span className="font-medium">{submittedEmail}</span>, recibiras
              instrucciones para restablecer tu contrasena.
            </p>
            <p className="text-sm text-gray-500">
              Revisa tambien tu carpeta de spam.
            </p>
            <div className="pt-4">
              <Link to="/login">
                <Button variant="outline" className="w-full">
                  <ArrowLeft className="h-4 w-4 mr-2" />
                  Volver al inicio de sesion
                </Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <div className="mx-auto w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center mb-4">
            <Mail className="h-6 w-6 text-primary-600" />
          </div>
          <CardTitle className="text-xl">¿Olvidaste tu contrasena?</CardTitle>
          <p className="text-gray-500 mt-2">
            Ingresa tu email y te enviaremos instrucciones para restablecerla.
          </p>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div>
              <label
                htmlFor="email"
                className="block text-sm font-medium text-gray-700 mb-1"
              >
                Email
              </label>
              <Input
                id="email"
                type="email"
                placeholder="tu@email.com"
                {...register('email')}
                className={errors.email ? 'border-red-500' : ''}
              />
              {errors.email && (
                <p className="text-sm text-red-500 mt-1">{errors.email.message}</p>
              )}
            </div>

            <Button type="submit" className="w-full" disabled={isSubmitting}>
              {isSubmitting ? 'Enviando...' : 'Enviar instrucciones'}
            </Button>
          </form>

          <div className="mt-6 text-center">
            <Link
              to="/login"
              className="text-sm text-gray-600 hover:text-gray-800 inline-flex items-center"
            >
              <ArrowLeft className="h-4 w-4 mr-1" />
              Volver al inicio de sesion
            </Link>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
