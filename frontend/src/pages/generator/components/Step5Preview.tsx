/**
 * Step 5: Preview & Generate Component
 * Review configuration and configure LLM credentials
 */

import { useState, memo } from 'react'
import {
  FileText,
  ListChecks,
  HelpCircle,
  Video,
  CheckCircle2,
  Sparkles,
  BookText,
  BookMarked,
  Sliders,
  BookOpen,
  AlertTriangle,
  Eye,
  EyeOff,
  Loader2,
} from 'lucide-react'
import {
  Button,
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  Badge,
  Modal,
} from '@/components/ui'
import type { WizardData, Unit } from '@/types'

// ============================================================================
// Props Interface
// ============================================================================

export interface Step5Props {
  data: WizardData
  selectedUnit?: Unit
  isGenerating: boolean
  onGenerate: () => void
  llmProvider: string
  setLlmProvider: (provider: string) => void
  llmApiKey: string
  setLlmApiKey: (key: string) => void
}

// ============================================================================
// Constants
// ============================================================================

const LLM_PROVIDERS = [
  { id: 'openai', name: 'OpenAI (GPT-4)', description: 'Modelos GPT-4, GPT-4 Turbo' },
  { id: 'anthropic', name: 'Anthropic (Claude)', description: 'Claude 3 Opus, Sonnet, Haiku' },
  { id: 'gemini', name: 'Google (Gemini)', description: 'Gemini Pro, Gemini Ultra' },
]

// ============================================================================
// Helper Functions
// ============================================================================

function getLabel(key: string, value: string | undefined): string {
  const labels: Record<string, Record<string, string>> = {
    explanation_style: { basic: 'Basico', intermediate: 'Intermedio', advanced: 'Avanzado' },
    pedagogical_approach: {
      step_by_step: 'Paso a paso',
      theoretical: 'Teorico',
      exam_prep: 'Prep. examen',
    },
    content_type: { theoretical: 'Teorico', programming: 'Programacion', mixed: 'Mixto' },
    theory_style: { formal: 'Formal', didactic: 'Didactico', examples_focused: 'Ejemplos' },
    theory_depth: { basic: 'Basico', intermediate: 'Intermedio', advanced: 'Avanzado' },
    exercise_types: { conceptual: 'Conceptuales', coding: 'De codigo', mixed: 'Mixtos' },
    include_solutions: { yes: 'Completas', hints: 'Solo pistas', no: 'Sin soluciones' },
    mcq_destination: { moodle: 'Moodle (GIFT)', google_forms: 'Google Forms', paper: 'Papel' },
    video_tone: { formal: 'Formal', approachable: 'Cercano', motivational: 'Motivacional' },
    video_focus: { conceptual: 'Conceptual', practical: 'Practico', review: 'Repaso' },
  }
  return labels[key]?.[value || ''] || value || '-'
}

// ============================================================================
// Summary Modal Content
// ============================================================================

interface SummaryModalContentProps {
  data: WizardData
  selectedUnit?: Unit
}

function SummaryModalContent({ data, selectedUnit }: SummaryModalContentProps) {
  return (
    <div className="space-y-6 max-h-[70vh] overflow-y-auto pr-2">
      {/* Selected Unit */}
      <div className="bg-indigo-50 rounded-lg p-4 border border-indigo-200">
        <h3 className="font-semibold text-indigo-900 mb-2 flex items-center gap-2">
          <BookMarked className="h-5 w-5" />
          Unidad Seleccionada
        </h3>
        <div className="grid grid-cols-2 gap-2 text-sm">
          <div>
            <span className="text-indigo-600">Numero:</span>{' '}
            <span className="font-medium text-indigo-900">Unidad {selectedUnit?.order}</span>
          </div>
          <div>
            <span className="text-indigo-600">Revision:</span>{' '}
            <span className="font-medium text-indigo-900">{selectedUnit?.revision || 'REV.0'}</span>
          </div>
          <div className="col-span-2">
            <span className="text-indigo-600">Titulo:</span>{' '}
            <span className="font-medium text-indigo-900">{selectedUnit?.title || 'Sin titulo'}</span>
          </div>
          {selectedUnit?.description && (
            <div className="col-span-2">
              <span className="text-indigo-600">Descripcion:</span>{' '}
              <span className="text-indigo-800">{selectedUnit.description}</span>
            </div>
          )}
        </div>
      </div>

      {/* Pedagogical Profile */}
      <div className="border-b border-gray-200 pb-4">
        <h3 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
          <Sliders className="h-5 w-5 text-primary-600" />
          Perfil Pedagogico Configurado
        </h3>
        <div className="grid grid-cols-2 gap-3 text-sm">
          <div className="bg-gray-50 rounded p-2">
            <span className="text-gray-500 block text-xs">Nivel de Explicacion</span>
            <span className="font-medium text-gray-900">
              {getLabel('explanation_style', data.profile.explanation_style)}
            </span>
          </div>
          <div className="bg-gray-50 rounded p-2">
            <span className="text-gray-500 block text-xs">Enfoque Pedagogico</span>
            <span className="font-medium text-gray-900">
              {getLabel('pedagogical_approach', data.profile.pedagogical_approach)}
            </span>
          </div>
          <div className="bg-gray-50 rounded p-2">
            <span className="text-gray-500 block text-xs">Tipo de Contenido</span>
            <span className="font-medium text-gray-900">
              {getLabel('content_type', data.profile.content_type)}
            </span>
          </div>
          {data.profile.programming_language && (
            <div className="bg-gray-50 rounded p-2">
              <span className="text-gray-500 block text-xs">Lenguaje</span>
              <span className="font-medium text-gray-900">
                {data.profile.programming_language.toUpperCase()}
              </span>
            </div>
          )}
          <div className="bg-gray-50 rounded p-2">
            <span className="text-gray-500 block text-xs">Estilo de Teoria</span>
            <span className="font-medium text-gray-900">
              {getLabel('theory_style', data.profile.theory_style)}
            </span>
          </div>
          <div className="bg-gray-50 rounded p-2">
            <span className="text-gray-500 block text-xs">Extension</span>
            <span className="font-medium text-gray-900">
              {data.profile.theory_extension || 10} paginas
            </span>
          </div>
        </div>
      </div>

      {/* Products to Generate */}
      <div className="border-b border-gray-200 pb-4">
        <h3 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
          <Sparkles className="h-5 w-5 text-amber-500" />
          Productos a Generar
        </h3>
        <div className="space-y-3">
          {/* Theory */}
          {data.generate_theory && (
            <div className="bg-blue-50 rounded-lg p-3 border border-blue-200">
              <div className="flex items-center gap-2 mb-2">
                <FileText className="h-4 w-4 text-blue-600" />
                <span className="font-medium text-blue-900">Teoria / Tutorial</span>
                <CheckCircle2 className="h-4 w-4 text-green-500 ml-auto" />
              </div>
              <div className="grid grid-cols-3 gap-2 text-xs text-blue-700">
                <span>Profundidad: {getLabel('theory_depth', data.profile.theory_depth)}</span>
                <span>Estilo: {getLabel('theory_style', data.profile.theory_style)}</span>
                <span>Extension: {data.profile.theory_extension} pags</span>
              </div>
            </div>
          )}

          {/* Exercises */}
          {data.generate_exercises && (
            <div className="bg-green-50 rounded-lg p-3 border border-green-200">
              <div className="flex items-center gap-2 mb-2">
                <ListChecks className="h-4 w-4 text-green-600" />
                <span className="font-medium text-green-900">Ejercicios de Programacion</span>
                <CheckCircle2 className="h-4 w-4 text-green-500 ml-auto" />
              </div>
              <div className="grid grid-cols-2 gap-2 text-xs text-green-700">
                <span>Cantidad: {data.profile.exercise_count} ejercicios</span>
                <span>Tipo: {getLabel('exercise_types', data.profile.exercise_types)}</span>
                <span>
                  Dificultad:{' '}
                  {data.profile.exercise_difficulty === 1
                    ? 'Facil'
                    : data.profile.exercise_difficulty === 2
                      ? 'Media'
                      : 'Dificil'}
                </span>
                <span>Soluciones: {getLabel('include_solutions', data.profile.include_solutions)}</span>
              </div>
            </div>
          )}

          {/* MCQ */}
          {data.generate_mcq && (
            <div className="bg-purple-50 rounded-lg p-3 border border-purple-200">
              <div className="flex items-center gap-2 mb-2">
                <HelpCircle className="h-4 w-4 text-purple-600" />
                <span className="font-medium text-purple-900">Preguntas Multiple Opcion</span>
                <CheckCircle2 className="h-4 w-4 text-green-500 ml-auto" />
              </div>
              <div className="grid grid-cols-3 gap-2 text-xs text-purple-700">
                <span>Cantidad: {data.profile.mcq_count} preguntas</span>
                <span>Destino: {getLabel('mcq_destination', data.profile.mcq_destination)}</span>
                <span>Justificacion: {data.profile.mcq_include_justification ? 'Si' : 'No'}</span>
              </div>
            </div>
          )}

          {/* Video */}
          {data.generate_video_script && (
            <div className="bg-red-50 rounded-lg p-3 border border-red-200">
              <div className="flex items-center gap-2 mb-2">
                <Video className="h-4 w-4 text-red-600" />
                <span className="font-medium text-red-900">Guion de Video</span>
                <CheckCircle2 className="h-4 w-4 text-green-500 ml-auto" />
              </div>
              <div className="grid grid-cols-3 gap-2 text-xs text-red-700">
                <span>Duracion: {data.profile.video_duration} minutos</span>
                <span>Tono: {getLabel('video_tone', data.profile.video_tone)}</span>
                <span>Enfoque: {getLabel('video_focus', data.profile.video_focus)}</span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Learning Context */}
      {selectedUnit?.learning_context && (
        <div className="pb-2">
          <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
            <BookOpen className="h-5 w-5 text-emerald-600" />
            Contexto de Aprendizaje
          </h3>
          <div className="bg-emerald-50 rounded-lg p-3 border border-emerald-200">
            <p className="text-sm text-emerald-800 whitespace-pre-wrap">
              {selectedUnit.learning_context}
            </p>
          </div>
        </div>
      )}

      {/* Info Note */}
      <div className="bg-amber-50 rounded-lg p-4 border border-amber-200">
        <h4 className="text-sm font-semibold text-amber-800 mb-2">Antes de generar</h4>
        <ul className="text-sm text-amber-700 space-y-1">
          <li>• Verifica que la configuracion sea correcta</li>
          <li>• La generacion puede tomar varios minutos dependiendo de los productos</li>
          <li>• Una vez iniciada, podras ver el progreso en tiempo real</li>
          <li>• Si necesitas cambiar algo, usa los botones "Anterior" para volver</li>
        </ul>
      </div>
    </div>
  )
}

// ============================================================================
// Main Component
// ============================================================================

export const Step5Preview = memo(function Step5Preview({
  data,
  selectedUnit,
  isGenerating,
  onGenerate,
  llmProvider,
  setLlmProvider,
  llmApiKey,
  setLlmApiKey,
}: Step5Props) {
  const [showSummaryModal, setShowSummaryModal] = useState(false)
  const [showApiKey, setShowApiKey] = useState(false)

  // Check if credentials are complete
  const hasValidCredentials = llmProvider && llmApiKey && llmApiKey.length >= 10

  const productsSelected = [
    data.generate_theory && 'Teoria/Tutorial',
    data.generate_exercises && `${data.profile.exercise_count} Ejercicios`,
    data.generate_mcq && `${data.profile.mcq_count} Preguntas MCQ`,
    data.generate_video_script && `Guion de ${data.profile.video_duration} min`,
  ].filter(Boolean)

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900 mb-2">Vista Previa</h2>
          <p className="text-sm text-gray-500">
            Revisa la configuracion antes de iniciar la generacion.
          </p>
        </div>
        <Button
          variant="primary"
          size="sm"
          onClick={() => setShowSummaryModal(true)}
          className="bg-green-600 hover:bg-green-700 text-white flex items-center gap-2"
        >
          <BookText className="h-4 w-4" />
          Resumen
        </Button>
      </div>

      {/* Summary Modal */}
      <Modal
        isOpen={showSummaryModal}
        onClose={() => setShowSummaryModal(false)}
        title="Resumen Completo de Configuracion"
        size="lg"
      >
        <SummaryModalContent data={data} selectedUnit={selectedUnit} />
        <div className="flex justify-end mt-4 pt-4 border-t border-gray-200">
          <Button variant="primary" onClick={() => setShowSummaryModal(false)}>
            Cerrar
          </Button>
        </div>
      </Modal>

      {/* Summary Card */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Resumen de Generacion</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          {/* Unit Info */}
          <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
            <BookMarked className="h-5 w-5 text-indigo-600" />
            <div>
              <p className="font-medium text-gray-900">
                Unidad {selectedUnit?.order}: {selectedUnit?.title}
              </p>
              <p className="text-sm text-gray-500">
                {selectedUnit?.description || 'Sin descripcion'}
              </p>
            </div>
          </div>

          {/* Profile Summary */}
          <div className="grid grid-cols-2 gap-3 text-sm">
            <div>
              <span className="text-gray-500">Nivel:</span>{' '}
              <span className="font-medium">{data.profile.explanation_style}</span>
            </div>
            <div>
              <span className="text-gray-500">Enfoque:</span>{' '}
              <span className="font-medium">
                {data.profile.pedagogical_approach?.replace('_', ' ')}
              </span>
            </div>
            <div>
              <span className="text-gray-500">Tipo:</span>{' '}
              <span className="font-medium">{data.profile.content_type}</span>
            </div>
            <div>
              <span className="text-gray-500">Extension:</span>{' '}
              <span className="font-medium">{data.profile.theory_extension} pags</span>
            </div>
          </div>

          {/* Products */}
          <div>
            <p className="text-sm text-gray-500 mb-2">Productos a generar:</p>
            <div className="flex flex-wrap gap-2">
              {productsSelected.map((product, index) => (
                <Badge key={`${product}-${index}`} variant="primary">
                  <CheckCircle2 className="h-3 w-3 mr-1" />
                  {product}
                </Badge>
              ))}
              {productsSelected.length === 0 && <Badge variant="default">Ninguno seleccionado</Badge>}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* LLM Provider Configuration - Required */}
      <Card className="border-amber-200 bg-amber-50">
        <CardHeader className="pb-3">
          <CardTitle className="text-base flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-amber-600" />
            Configuracion del Proveedor LLM
            <Badge className="bg-red-100 text-red-700 text-xs ml-2">Obligatorio</Badge>
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <p className="text-sm text-amber-800">
            Para generar contenido, debes proporcionar tus credenciales de un proveedor de LLM. Tu
            API Key no se almacena y solo se usa para esta sesion de generacion.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Provider Selection */}
            <div className="space-y-2">
              <label className="block text-sm font-medium text-gray-700">Proveedor LLM *</label>
              <select
                value={llmProvider}
                onChange={(e) => setLlmProvider(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg bg-white focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              >
                <option value="">Selecciona un proveedor...</option>
                {LLM_PROVIDERS.map((provider) => (
                  <option key={provider.id} value={provider.id}>
                    {provider.name}
                  </option>
                ))}
              </select>
              {llmProvider && (
                <p className="text-xs text-gray-500">
                  {LLM_PROVIDERS.find((p) => p.id === llmProvider)?.description}
                </p>
              )}
            </div>

            {/* API Key Input */}
            <div className="space-y-2">
              <label className="block text-sm font-medium text-gray-700">API Key *</label>
              <div className="relative">
                <input
                  type={showApiKey ? 'text' : 'password'}
                  value={llmApiKey}
                  onChange={(e) => setLlmApiKey(e.target.value)}
                  placeholder={
                    llmProvider === 'openai'
                      ? 'sk-...'
                      : llmProvider === 'anthropic'
                        ? 'sk-ant-...'
                        : 'AIza...'
                  }
                  className="w-full px-3 py-2 pr-10 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
                <button
                  type="button"
                  onClick={() => setShowApiKey(!showApiKey)}
                  className="absolute inset-y-0 right-0 flex items-center pr-3 text-gray-400 hover:text-gray-600"
                >
                  {showApiKey ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
              <p className="text-xs text-gray-500">
                Tu API Key se enviara de forma segura y no se almacenara.
              </p>
            </div>
          </div>

          {/* Validation Message */}
          {!hasValidCredentials && (
            <div className="flex items-center gap-2 text-amber-700 bg-amber-100 p-3 rounded-lg">
              <AlertTriangle className="h-4 w-4 flex-shrink-0" />
              <span className="text-sm">
                {!llmProvider
                  ? 'Selecciona un proveedor LLM para continuar.'
                  : !llmApiKey
                    ? 'Ingresa tu API Key para poder generar contenido.'
                    : 'La API Key debe tener al menos 10 caracteres.'}
              </span>
            </div>
          )}

          {hasValidCredentials && (
            <div className="flex items-center gap-2 text-green-700 bg-green-100 p-3 rounded-lg">
              <CheckCircle2 className="h-4 w-4 flex-shrink-0" />
              <span className="text-sm">
                Credenciales configuradas. Listo para generar con{' '}
                {LLM_PROVIDERS.find((p) => p.id === llmProvider)?.name}.
              </span>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Generate Button */}
      <div className="flex justify-center">
        <Button
          size="lg"
          onClick={onGenerate}
          disabled={isGenerating || productsSelected.length === 0 || !hasValidCredentials}
          className="min-w-[200px]"
        >
          {isGenerating ? (
            <>
              <Loader2 className="h-5 w-5 mr-2 animate-spin" />
              Generando...
            </>
          ) : (
            <>
              <Sparkles className="h-5 w-5 mr-2" />
              Iniciar Generacion
            </>
          )}
        </Button>
      </div>

      {productsSelected.length === 0 && (
        <p className="text-center text-sm text-amber-600">
          Debes seleccionar al menos un producto en el paso 3.
        </p>
      )}

      {productsSelected.length > 0 && !hasValidCredentials && (
        <p className="text-center text-sm text-amber-600">
          Configura tus credenciales LLM arriba para habilitar la generacion.
        </p>
      )}
    </div>
  )
})