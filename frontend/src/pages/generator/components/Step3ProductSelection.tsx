/**
 * Step 3: Product Selection Component
 * Select which content to generate (Theory, Exercises, MCQ, Video Script)
 */

import { useState, memo } from 'react'
import {
  FileText,
  ListChecks,
  HelpCircle,
  Video,
  CheckCircle2,
} from 'lucide-react'
import { Button, Card, CardContent, Badge, Modal } from '@/components/ui'
import type { WizardData } from '@/types'
import { getProfileLabel } from '../hooks'

// ============================================================================
// Props Interface
// ============================================================================

export interface Step3Props {
  data: WizardData
  onChange: (updates: Partial<WizardData>) => void
}

// ============================================================================
// Product Card Data
// ============================================================================

function getProducts(profile: WizardData['profile']) {
  return [
    {
      key: 'generate_theory',
      icon: FileText,
      title: 'Teoria / Tutorial',
      description: 'Contenido teorico con explicaciones, ejemplos y resumen',
      color: 'text-blue-600',
      bgColor: 'bg-blue-50',
      config: [
        { label: 'Estilo', value: getProfileLabel('theory_style', profile.theory_style) },
        { label: 'Extension', value: `${profile.theory_extension} pags` },
        { label: 'Nivel', value: getProfileLabel('explanation_style', profile.explanation_style) },
      ],
    },
    {
      key: 'generate_exercises',
      icon: ListChecks,
      title: 'Ejercicios de Programacion',
      description: 'Ejercicios practicos con soluciones y pistas',
      color: 'text-green-600',
      bgColor: 'bg-green-50',
      config: [
        { label: 'Cantidad', value: `${profile.exercise_count} ejercicios` },
        { label: 'Tipo', value: getProfileLabel('exercise_types', profile.exercise_types) },
        { label: 'Dificultad', value: profile.exercise_difficulty === 1 ? 'Facil' : profile.exercise_difficulty === 2 ? 'Media' : 'Dificil' },
      ],
    },
    {
      key: 'generate_mcq',
      icon: HelpCircle,
      title: 'Preguntas Multiple Opcion',
      description: 'Banco de preguntas para Moodle o Google Forms',
      color: 'text-purple-600',
      bgColor: 'bg-purple-50',
      config: [
        { label: 'Cantidad', value: `${profile.mcq_count} preguntas` },
        { label: 'Destino', value: getProfileLabel('mcq_destination', profile.mcq_destination) },
        { label: 'Justificacion', value: profile.mcq_include_justification ? 'Si' : 'No' },
      ],
    },
    {
      key: 'generate_video_script',
      icon: Video,
      title: 'Guion de Video',
      description: 'Script para crear video explicativo',
      color: 'text-red-600',
      bgColor: 'bg-red-50',
      config: [
        { label: 'Duracion', value: `${profile.video_duration} min` },
        { label: 'Tono', value: getProfileLabel('video_tone', profile.video_tone) },
        { label: 'Enfoque', value: getProfileLabel('video_focus', profile.video_focus) },
      ],
    },
  ]
}

// ============================================================================
// Products Guide Modal
// ============================================================================

function ProductsGuideContent() {
  return (
    <div className="space-y-6 max-h-[70vh] overflow-y-auto pr-2">
      {/* Teoria */}
      <div className="border-b border-gray-200 pb-4">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <FileText className="h-5 w-5 text-blue-600" />
          Teoria / Tutorial
          <Badge className="bg-amber-100 text-amber-700 text-xs">Obligatorio</Badge>
        </h3>
        <p className="text-sm text-gray-600 mb-3">
          Genera contenido teorico educativo completo para la unidad seleccionada.
        </p>
        <div className="bg-blue-50 rounded-lg p-3 text-sm">
          <p className="font-medium text-blue-800 mb-2">Incluye:</p>
          <ul className="list-disc list-inside text-blue-700 space-y-1">
            <li>Introduccion y objetivos de aprendizaje</li>
            <li>Desarrollo teorico con explicaciones detalladas</li>
            <li>Ejemplos practicos y analogias</li>
            <li>Resumen y puntos clave</li>
            <li>Generacion de PDF descargable</li>
          </ul>
        </div>
        <p className="text-xs text-amber-600 mt-2 italic">
          Este producto es la base para los demas. Debe seleccionarse siempre.
        </p>
      </div>

      {/* Ejercicios */}
      <div className="border-b border-gray-200 pb-4">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <ListChecks className="h-5 w-5 text-green-600" />
          Ejercicios de Programacion
        </h3>
        <p className="text-sm text-gray-600 mb-3">
          Crea ejercicios practicos de programacion basados en el contenido teorico.
        </p>
        <div className="bg-green-50 rounded-lg p-3 text-sm">
          <p className="font-medium text-green-800 mb-2">Incluye:</p>
          <ul className="list-disc list-inside text-green-700 space-y-1">
            <li>Ejercicios con diferentes niveles de dificultad</li>
            <li>Enunciados claros con ejemplos de entrada/salida</li>
            <li>Pistas para guiar al estudiante</li>
            <li>Soluciones completas (opcional)</li>
          </ul>
        </div>
      </div>

      {/* MCQ */}
      <div className="border-b border-gray-200 pb-4">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <HelpCircle className="h-5 w-5 text-purple-600" />
          Preguntas Multiple Opcion (MCQ)
        </h3>
        <p className="text-sm text-gray-600 mb-3">
          Genera un banco de preguntas para evaluaciones automatizadas.
        </p>
        <div className="bg-purple-50 rounded-lg p-3 text-sm">
          <p className="font-medium text-purple-800 mb-2">Incluye:</p>
          <ul className="list-disc list-inside text-purple-700 space-y-1">
            <li>Preguntas con 4 opciones de respuesta</li>
            <li>Variedad de dificultades</li>
            <li>Justificacion de respuesta correcta (opcional)</li>
            <li>Exportacion formato GIFT para Moodle</li>
          </ul>
        </div>
      </div>

      {/* Video */}
      <div className="pb-2">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <Video className="h-5 w-5 text-red-600" />
          Guion de Video
        </h3>
        <p className="text-sm text-gray-600 mb-3">
          Crea un script para grabar videos explicativos del tema.
        </p>
        <div className="bg-red-50 rounded-lg p-3 text-sm">
          <p className="font-medium text-red-800 mb-2">Incluye:</p>
          <ul className="list-disc list-inside text-red-700 space-y-1">
            <li>Guion completo con tiempos estimados</li>
            <li>Estructura: introduccion, desarrollo, cierre</li>
            <li>Indicaciones para recursos visuales</li>
            <li>Ideal para NotebookLM o grabacion manual</li>
          </ul>
        </div>
      </div>
    </div>
  )
}

// ============================================================================
// Main Component
// ============================================================================

export const Step3ProductSelection = memo(function Step3ProductSelection({
  data,
  onChange,
}: Step3Props) {
  const [showCardsModal, setShowCardsModal] = useState(false)
  const { profile } = data
  const products = getProducts(profile)

  // Get selected products summary
  const selectedSummary = [
    data.generate_theory && 'Teoria',
    data.generate_exercises && 'Ejercicios',
    data.generate_mcq && 'Preguntas MCQ',
    data.generate_video_script && 'Guion Video',
  ].filter(Boolean).join(', ') || 'Ninguno - selecciona al menos uno'

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900 mb-2">Que Contenido Generar?</h2>
          <p className="text-sm text-gray-500">
            Selecciona los productos que deseas generar. La configuracion mostrada viene del perfil pedagogico.
          </p>
          <p className="text-xs text-amber-600 mt-1 font-medium">
            * Teoria/Tutorial es obligatorio - los demas productos dependen de el.
          </p>
        </div>
        <Button
          variant="primary"
          size="sm"
          onClick={() => setShowCardsModal(true)}
          className="bg-green-600 hover:bg-green-700 text-white flex items-center gap-2"
        >
          <HelpCircle className="h-4 w-4" />
          Que hace cada Card
        </Button>
      </div>

      {/* Products Guide Modal */}
      <Modal
        isOpen={showCardsModal}
        onClose={() => setShowCardsModal(false)}
        title="Guia de Productos Generables"
        size="lg"
      >
        <ProductsGuideContent />
        <div className="flex justify-end mt-4 pt-4 border-t border-gray-200">
          <Button variant="primary" onClick={() => setShowCardsModal(false)}>
            Entendido
          </Button>
        </div>
      </Modal>

      {/* Profile Summary */}
      <Card className="bg-gray-50 border-gray-200">
        <CardContent className="py-3">
          <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-gray-600">
            <span><strong>Nivel:</strong> {getProfileLabel('explanation_style', profile.explanation_style)}</span>
            <span><strong>Enfoque:</strong> {getProfileLabel('pedagogical_approach', profile.pedagogical_approach)}</span>
            <span><strong>Contenido:</strong> {getProfileLabel('content_type', profile.content_type)}</span>
            {profile.programming_language && <span><strong>Lenguaje:</strong> {profile.programming_language}</span>}
          </div>
        </CardContent>
      </Card>

      {/* Product Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {products.map((product) => {
          const isSelected = data[product.key as keyof WizardData] as boolean
          const Icon = product.icon

          return (
            <button
              key={product.key}
              type="button"
              onClick={() => onChange({ [product.key]: !isSelected })}
              className={`p-4 text-left border-2 rounded-xl transition-all ${
                isSelected
                  ? `border-primary-500 ${product.bgColor} ring-2 ring-primary-200`
                  : 'border-gray-200 hover:border-gray-300'
              }`}
            >
              <div className="flex items-start gap-3">
                <div className={`p-2 rounded-lg ${product.bgColor}`}>
                  <Icon className={`h-6 w-6 ${product.color}`} />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between">
                    <h3 className="font-medium text-gray-900">{product.title}</h3>
                    <div className={`w-5 h-5 rounded-full border-2 flex items-center justify-center ${
                      isSelected
                        ? 'border-primary-500 bg-primary-500'
                        : 'border-gray-300'
                    }`}>
                      {isSelected && <CheckCircle2 className="h-4 w-4 text-white" />}
                    </div>
                  </div>
                  <p className="text-sm text-gray-500 mt-1">{product.description}</p>

                  {/* Config Badges */}
                  <div className="flex flex-wrap gap-1 mt-2">
                    {product.config.map((cfg, idx) => (
                      <span
                        key={idx}
                        className={`inline-flex items-center px-2 py-0.5 rounded text-xs ${
                          isSelected ? 'bg-white/70 text-gray-700' : 'bg-gray-100 text-gray-600'
                        }`}
                      >
                        {cfg.label}: {cfg.value}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </button>
          )
        })}
      </div>

      {/* Summary */}
      <Card className="border-dashed">
        <CardContent className="py-4">
          <p className="text-sm text-gray-500">
            <strong className="text-gray-700">Seleccionados:</strong> {selectedSummary}
          </p>
        </CardContent>
      </Card>
    </div>
  )
})
