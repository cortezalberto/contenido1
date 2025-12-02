/**
 * Generation Modals Component
 * Confirmation and progress modals for content generation
 */

import { memo } from 'react'
import {
  FileText,
  ListChecks,
  HelpCircle,
  Video,
  Sparkles,
  AlertTriangle,
  Loader2,
  CheckCircle2,
} from 'lucide-react'
import { Button, Badge, Modal } from '@/components/ui'
import type { WizardData } from '@/types'
import type { GenerationProgress, GenerationStatus } from '../hooks/useGeneration'

// ============================================================================
// Generation Status Badge
// ============================================================================

interface GenerationStatusBadgeProps {
  status: GenerationStatus
}

export const GenerationStatusBadge = memo(function GenerationStatusBadge({
  status,
}: GenerationStatusBadgeProps) {
  switch (status) {
    case 'pending':
      return <Badge variant="default">Pendiente</Badge>
    case 'generating':
      return (
        <Badge variant="primary" className="flex items-center gap-1">
          <Loader2 className="h-3 w-3 animate-spin" />
          Generando...
        </Badge>
      )
    case 'success':
      return (
        <Badge variant="success" className="flex items-center gap-1">
          <CheckCircle2 className="h-3 w-3" />
          Completado
        </Badge>
      )
    case 'error':
      return (
        <Badge variant="danger" className="flex items-center gap-1">
          <AlertTriangle className="h-3 w-3" />
          Error
        </Badge>
      )
  }
})

// ============================================================================
// Confirmation Modal
// ============================================================================

interface ConfirmationModalProps {
  isOpen: boolean
  onClose: () => void
  onConfirm: () => void
  wizardData: WizardData
  generationError: string | null
}

export const ConfirmationModal = memo(function ConfirmationModal({
  isOpen,
  onClose,
  onConfirm,
  wizardData,
  generationError,
}: ConfirmationModalProps) {
  const selectedProductsCount = [
    wizardData.generate_theory,
    wizardData.generate_exercises,
    wizardData.generate_mcq,
    wizardData.generate_video_script,
  ].filter(Boolean).length

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Confirmar Generacion">
      <div className="space-y-4">
        <div className="flex items-start gap-3 p-4 bg-blue-50 rounded-lg">
          <Sparkles className="h-5 w-5 text-blue-600 mt-0.5" />
          <div>
            <p className="text-sm text-blue-800">
              Estas a punto de generar contenido usando{' '}
              <strong>Inteligencia Artificial (LLM)</strong>.
            </p>
            <p className="text-sm text-blue-700 mt-2">
              Este proceso se comunicara con el proveedor de LLM configurado y puede tomar varios
              minutos dependiendo de la cantidad de contenido seleccionado.
            </p>
          </div>
        </div>

        <div className="bg-gray-50 rounded-lg p-4">
          <p className="text-sm font-medium text-gray-700 mb-2">Contenido a generar:</p>
          <ul className="space-y-1 text-sm text-gray-600">
            {wizardData.generate_theory && (
              <li className="flex items-center gap-2">
                <FileText className="h-4 w-4 text-blue-600" />
                Teoria / Tutorial ({wizardData.profile.theory_extension} paginas aprox.)
              </li>
            )}
            {wizardData.generate_exercises && (
              <li className="flex items-center gap-2">
                <ListChecks className="h-4 w-4 text-green-600" />
                {wizardData.profile.exercise_count} Ejercicios de Programacion
              </li>
            )}
            {wizardData.generate_mcq && (
              <li className="flex items-center gap-2">
                <HelpCircle className="h-4 w-4 text-purple-600" />
                {wizardData.profile.mcq_count} Preguntas Multiple Opcion
              </li>
            )}
            {wizardData.generate_video_script && (
              <li className="flex items-center gap-2">
                <Video className="h-4 w-4 text-red-600" />
                Guion de Video ({wizardData.profile.video_duration} minutos)
              </li>
            )}
          </ul>
        </div>

        <div className="flex items-center gap-2 p-3 bg-amber-50 rounded-lg">
          <AlertTriangle className="h-4 w-4 text-amber-600" />
          <p className="text-xs text-amber-700">
            El proceso puede tardar entre 1-5 minutos por cada producto seleccionado.
          </p>
        </div>

        {generationError && (
          <div className="flex items-center gap-2 p-3 bg-red-50 rounded-lg">
            <AlertTriangle className="h-4 w-4 text-red-600" />
            <p className="text-sm text-red-700">{generationError}</p>
          </div>
        )}

        <div className="flex justify-end gap-3 pt-2">
          <Button variant="outline" onClick={onClose}>
            Cancelar
          </Button>
          <Button onClick={onConfirm}>
            <Sparkles className="h-4 w-4 mr-2" />
            Confirmar y Generar ({selectedProductsCount} producto
            {selectedProductsCount !== 1 ? 's' : ''})
          </Button>
        </div>
      </div>
    </Modal>
  )
})

// ============================================================================
// Progress Modal
// ============================================================================

interface ProgressModalProps {
  isOpen: boolean
  wizardData: WizardData
  progress: GenerationProgress
}

export const ProgressModal = memo(function ProgressModal({
  isOpen,
  wizardData,
  progress,
}: ProgressModalProps) {
  return (
    <Modal isOpen={isOpen} onClose={() => {}} title="Generando Contenido...">
      <div className="space-y-4">
        <div className="flex items-center justify-center py-4">
          <Loader2 className="h-12 w-12 text-primary-600 animate-spin" />
        </div>
        <p className="text-center text-sm text-gray-600">
          Comunicandose con el proveedor de LLM. Por favor espera...
        </p>

        <div className="space-y-3 pt-4">
          {wizardData.generate_theory && (
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div className="flex items-center gap-2">
                <FileText className="h-4 w-4 text-blue-600" />
                <span className="text-sm">Teoria</span>
              </div>
              <GenerationStatusBadge status={progress.theory} />
            </div>
          )}
          {wizardData.generate_exercises && (
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div className="flex items-center gap-2">
                <ListChecks className="h-4 w-4 text-green-600" />
                <span className="text-sm">Ejercicios</span>
              </div>
              <GenerationStatusBadge status={progress.exercises} />
            </div>
          )}
          {wizardData.generate_mcq && (
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div className="flex items-center gap-2">
                <HelpCircle className="h-4 w-4 text-purple-600" />
                <span className="text-sm">Preguntas MCQ</span>
              </div>
              <GenerationStatusBadge status={progress.mcq} />
            </div>
          )}
          {wizardData.generate_video_script && (
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div className="flex items-center gap-2">
                <Video className="h-4 w-4 text-red-600" />
                <span className="text-sm">Guion de Video</span>
              </div>
              <GenerationStatusBadge status={progress.video_script} />
            </div>
          )}
        </div>
      </div>
    </Modal>
  )
})

// ============================================================================
// Profile Saved Popup
// ============================================================================

interface ProfileSavedPopupProps {
  isVisible: boolean
  onClose: () => void
}

export const ProfileSavedPopup = memo(function ProfileSavedPopup({
  isVisible,
  onClose,
}: ProfileSavedPopupProps) {
  if (!isVisible) return null

  return (
    <div className="fixed bottom-6 right-6 z-50 animate-in slide-in-from-bottom-4 fade-in duration-300">
      <div className="flex items-center gap-3 bg-green-600 text-white px-4 py-3 rounded-lg shadow-lg">
        <CheckCircle2 className="h-5 w-5" />
        <span className="font-medium">Perfil pedagogico guardado correctamente</span>
        <button
          onClick={onClose}
          className="ml-2 p-1 hover:bg-green-700 rounded transition-colors"
        >
          <span className="sr-only">Cerrar</span>
          <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
    </div>
  )
})