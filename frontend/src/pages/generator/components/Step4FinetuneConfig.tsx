/**
 * Step 4: Fine-tune Configuration Component
 * Detailed configuration for each selected product
 */

import { useState, memo } from 'react'
import {
  FileText,
  ListChecks,
  HelpCircle,
  Video,
  CheckCircle2,
  Sliders,
} from 'lucide-react'
import {
  Button,
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  Modal,
} from '@/components/ui'
import type {
  WizardData,
  UnitProfileFormData,
  ExerciseType,
  SolutionInclude,
  MCQDestination,
  VideoTone,
  VideoFocus,
} from '@/types'

// ============================================================================
// Props Interface
// ============================================================================

export interface Step4Props {
  data: WizardData
  onChange: (updates: Partial<WizardData>) => void
}

// ============================================================================
// Configuration Help Modal Content
// ============================================================================

function ConfigHelpContent() {
  return (
    <div className="space-y-6 max-h-[70vh] overflow-y-auto pr-2">
      {/* Introduction */}
      <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
        <p className="text-sm text-gray-700">
          En esta seccion puedes ajustar los parametros especificos de cada producto que seleccionaste.
          La <strong>Teoria</strong> ya viene configurada desde el Perfil Pedagogico, pero los demas
          productos tienen opciones adicionales que puedes personalizar.
        </p>
      </div>

      {/* Theory */}
      <div className="border-b border-gray-200 pb-4">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <FileText className="h-5 w-5 text-blue-600" />
          Teoria / Tutorial
        </h3>
        <p className="text-sm text-gray-600 mb-3">
          El resumen de teoria muestra como se generara el contenido basado en tu configuracion del Perfil Pedagogico.
        </p>
        <div className="bg-blue-50 rounded-lg p-3 text-sm">
          <p className="text-blue-800">
            <strong>No requiere ajustes adicionales.</strong> Los parametros como nivel de explicacion,
            enfoque pedagogico, estilo y extension ya fueron definidos en el paso anterior.
          </p>
        </div>
      </div>

      {/* Exercises */}
      <div className="border-b border-gray-200 pb-4">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <ListChecks className="h-5 w-5 text-green-600" />
          Ejercicios de Programacion
        </h3>
        <p className="text-sm text-gray-600 mb-3">
          Configura como se generaran los ejercicios practicos.
        </p>
        <ul className="space-y-2 text-sm">
          <li className="flex gap-2">
            <span className="font-medium text-green-700 min-w-[140px]">Cantidad:</span>
            <span className="text-gray-600">Numero total de ejercicios a generar (5-50). Mas ejercicios = mayor variedad.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-green-700 min-w-[140px]">Tipo:</span>
            <span className="text-gray-600">Conceptuales (teoria aplicada), Codigo (programacion pura) o Mixtos (ambos).</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-green-700 min-w-[140px]">Dificultad:</span>
            <span className="text-gray-600">Nivel general: Facil (basico), Media (intermedio), Dificil (avanzado).</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-green-700 min-w-[140px]">Soluciones:</span>
            <span className="text-gray-600">Incluir soluciones completas, solo pistas para guiar, o sin soluciones.</span>
          </li>
        </ul>
      </div>

      {/* MCQ */}
      <div className="border-b border-gray-200 pb-4">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <HelpCircle className="h-5 w-5 text-purple-600" />
          Preguntas Multiple Opcion (MCQ)
        </h3>
        <p className="text-sm text-gray-600 mb-3">
          Configura el banco de preguntas para evaluaciones.
        </p>
        <ul className="space-y-2 text-sm">
          <li className="flex gap-2">
            <span className="font-medium text-purple-700 min-w-[140px]">Cantidad:</span>
            <span className="text-gray-600">Numero de preguntas a generar (5-30). Se distribuyen en diferentes dificultades.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-purple-700 min-w-[140px]">Destino:</span>
            <span className="text-gray-600">Moodle (formato GIFT importable), Google Forms, o Papel para imprimir.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-purple-700 min-w-[140px]">Justificacion:</span>
            <span className="text-gray-600">Si se activa, cada pregunta incluye explicacion de por que la respuesta es correcta.</span>
          </li>
        </ul>
      </div>

      {/* Video */}
      <div className="pb-2">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <Video className="h-5 w-5 text-red-600" />
          Guion de Video
        </h3>
        <p className="text-sm text-gray-600 mb-3">
          Configura el script para crear contenido audiovisual.
        </p>
        <ul className="space-y-2 text-sm">
          <li className="flex gap-2">
            <span className="font-medium text-red-700 min-w-[140px]">Duracion:</span>
            <span className="text-gray-600">Tiempo estimado del video en minutos (3-20). Afecta la profundidad del contenido.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-red-700 min-w-[140px]">Tono:</span>
            <span className="text-gray-600">Formal (academico), Cercano (conversacional), Motivacional (energico).</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-red-700 min-w-[140px]">Enfoque:</span>
            <span className="text-gray-600">Conceptual (teoria), Practico (ejemplos aplicados), Repaso (resumen rapido).</span>
          </li>
        </ul>
      </div>

      {/* Final Tip */}
      <div className="bg-amber-50 rounded-lg p-4 border border-amber-200">
        <h4 className="text-sm font-semibold text-amber-800 mb-2">Recuerda</h4>
        <p className="text-sm text-amber-700">
          Solo veras las opciones de configuracion para los productos que hayas seleccionado en el paso anterior.
          Si quieres agregar mas productos, puedes volver atras con el boton "Anterior".
        </p>
      </div>
    </div>
  )
}

// ============================================================================
// Helper Functions
// ============================================================================

function getStyleLabel(style: string): string {
  const labels: Record<string, string> = {
    basic: 'Basico',
    intermediate: 'Intermedio',
    advanced: 'Avanzado',
    step_by_step: 'Paso a paso',
    theoretical: 'Teorico',
    exam_prep: 'Preparacion para examen',
    programming: 'Programacion',
    mixed: 'Mixto',
    formal: 'Formal academico',
    didactic: 'Didactico y amigable',
    examples_focused: 'Enfocado en ejemplos',
  }
  return labels[style] || style
}

// ============================================================================
// Main Component
// ============================================================================

export const Step4FinetuneConfig = memo(function Step4FinetuneConfig({
  data,
  onChange,
}: Step4Props) {
  const [showConfigHelpModal, setShowConfigHelpModal] = useState(false)

  const updateProfile = (updates: Partial<UnitProfileFormData>) => {
    onChange({
      profile: { ...data.profile, ...updates },
    })
  }

  // Check if other products are selected besides theory
  const hasOtherProducts =
    data.generate_exercises || data.generate_mcq || data.generate_video_script

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900 mb-2">Ajustes Detallados</h2>
          <p className="text-sm text-gray-500">
            {hasOtherProducts
              ? 'Resumen de teoria y configuracion de parametros para cada producto seleccionado.'
              : 'Resumen de como se generara el contenido teorico basado en tu configuracion.'}
          </p>
        </div>
        <Button
          variant="primary"
          size="sm"
          onClick={() => setShowConfigHelpModal(true)}
          className="bg-green-600 hover:bg-green-700 text-white flex items-center gap-2"
        >
          <HelpCircle className="h-4 w-4" />
          Que se configura aca?
        </Button>
      </div>

      {/* Config Help Modal */}
      <Modal
        isOpen={showConfigHelpModal}
        onClose={() => setShowConfigHelpModal(false)}
        title="Guia de Ajustes Detallados"
        size="lg"
      >
        <ConfigHelpContent />
        <div className="flex justify-end mt-4 pt-4 border-t border-gray-200">
          <Button variant="primary" onClick={() => setShowConfigHelpModal(false)}>
            Entendido
          </Button>
        </div>
      </Modal>

      {/* Theory Summary - always shown when theory is selected */}
      {data.generate_theory && (
        <Card className="border-blue-200 bg-gradient-to-br from-blue-50 to-white">
          <CardHeader className="pb-3">
            <CardTitle className="text-base flex items-center gap-2">
              <FileText className="h-5 w-5 text-blue-600" />
              Resumen de Generacion - Teoria / Tutorial
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm text-gray-600">
              El contenido teorico se generara con las siguientes caracteristicas:
            </p>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Left Column - Configuration Summary */}
              <div className="space-y-3">
                <div className="bg-white rounded-lg p-3 border border-blue-100">
                  <h4 className="text-xs font-semibold text-gray-500 uppercase mb-2">
                    Configuracion Pedagogica
                  </h4>
                  <ul className="space-y-2 text-sm">
                    <li className="flex justify-between">
                      <span className="text-gray-600">Nivel de explicacion:</span>
                      <span className="font-medium text-blue-700">
                        {getStyleLabel(data.profile.explanation_style || 'intermediate')}
                      </span>
                    </li>
                    <li className="flex justify-between">
                      <span className="text-gray-600">Enfoque pedagogico:</span>
                      <span className="font-medium text-blue-700">
                        {getStyleLabel(data.profile.pedagogical_approach || 'step_by_step')}
                      </span>
                    </li>
                    <li className="flex justify-between">
                      <span className="text-gray-600">Tipo de contenido:</span>
                      <span className="font-medium text-blue-700">
                        {getStyleLabel(data.profile.content_type || 'mixed')}
                      </span>
                    </li>
                    {data.profile.programming_language && (
                      <li className="flex justify-between">
                        <span className="text-gray-600">Lenguaje:</span>
                        <span className="font-medium text-blue-700">
                          {data.profile.programming_language.toUpperCase()}
                        </span>
                      </li>
                    )}
                  </ul>
                </div>

                <div className="bg-white rounded-lg p-3 border border-blue-100">
                  <h4 className="text-xs font-semibold text-gray-500 uppercase mb-2">
                    Formato de Teoria
                  </h4>
                  <ul className="space-y-2 text-sm">
                    <li className="flex justify-between">
                      <span className="text-gray-600">Estilo de redaccion:</span>
                      <span className="font-medium text-blue-700">
                        {getStyleLabel(data.profile.theory_style || 'didactic')}
                      </span>
                    </li>
                    <li className="flex justify-between">
                      <span className="text-gray-600">Extension aproximada:</span>
                      <span className="font-medium text-blue-700">
                        {data.profile.theory_extension || 10} paginas
                      </span>
                    </li>
                    <li className="flex justify-between">
                      <span className="text-gray-600">Profundidad:</span>
                      <span className="font-medium text-blue-700">
                        {getStyleLabel(data.profile.theory_depth || 'intermediate')}
                      </span>
                    </li>
                  </ul>
                </div>
              </div>

              {/* Right Column - What will be generated */}
              <div className="space-y-3">
                <div className="bg-white rounded-lg p-3 border border-blue-100">
                  <h4 className="text-xs font-semibold text-gray-500 uppercase mb-2">
                    El documento incluira
                  </h4>
                  <ul className="space-y-1.5 text-sm text-gray-700">
                    <li className="flex items-center gap-2">
                      <CheckCircle2 className="h-4 w-4 text-green-500 flex-shrink-0" />
                      Introduccion y contexto del tema
                    </li>
                    <li className="flex items-center gap-2">
                      <CheckCircle2 className="h-4 w-4 text-green-500 flex-shrink-0" />
                      Objetivos de aprendizaje claros
                    </li>
                    <li className="flex items-center gap-2">
                      <CheckCircle2 className="h-4 w-4 text-green-500 flex-shrink-0" />
                      Desarrollo teorico estructurado
                    </li>
                    <li className="flex items-center gap-2">
                      <CheckCircle2 className="h-4 w-4 text-green-500 flex-shrink-0" />
                      Ejemplos practicos ilustrativos
                    </li>
                    <li className="flex items-center gap-2">
                      <CheckCircle2 className="h-4 w-4 text-green-500 flex-shrink-0" />
                      {data.profile.content_type === 'programming' ||
                      data.profile.content_type === 'mixed'
                        ? 'Codigo con explicaciones detalladas'
                        : 'Analogias y casos de uso'}
                    </li>
                    <li className="flex items-center gap-2">
                      <CheckCircle2 className="h-4 w-4 text-green-500 flex-shrink-0" />
                      Resumen y puntos clave
                    </li>
                    <li className="flex items-center gap-2">
                      <CheckCircle2 className="h-4 w-4 text-green-500 flex-shrink-0" />
                      PDF descargable generado
                    </li>
                  </ul>
                </div>

                {!hasOtherProducts && (
                  <div className="bg-amber-50 rounded-lg p-3 border border-amber-200">
                    <h4 className="text-xs font-semibold text-amber-700 uppercase mb-2">Tip</h4>
                    <p className="text-xs text-amber-700">
                      Si deseas generar ejercicios, preguntas o guion de video, vuelve al paso
                      anterior y selecciona los productos adicionales. Todos se basaran en este
                      contenido teorico.
                    </p>
                  </div>
                )}
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Exercises Configuration */}
      {data.generate_exercises && (
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base flex items-center gap-2">
              <ListChecks className="h-5 w-5 text-green-600" />
              Ejercicios de Programacion
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-700">
                  Cantidad de ejercicios
                </label>
                <input
                  type="number"
                  min="5"
                  max="50"
                  value={data.profile.exercise_count || 20}
                  onChange={(e) => updateProfile({ exercise_count: parseInt(e.target.value) })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                />
              </div>
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-700">
                  Tipo de ejercicios
                </label>
                <select
                  value={data.profile.exercise_types || 'mixed'}
                  onChange={(e) => updateProfile({ exercise_types: e.target.value as ExerciseType })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                >
                  <option value="conceptual">Conceptuales</option>
                  <option value="coding">De codigo</option>
                  <option value="mixed">Mixtos</option>
                </select>
              </div>
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-700">Dificultad (1-3)</label>
                <input
                  type="range"
                  min="1"
                  max="3"
                  value={data.profile.exercise_difficulty || 2}
                  onChange={(e) => updateProfile({ exercise_difficulty: parseInt(e.target.value) })}
                  className="w-full"
                />
                <div className="flex justify-between text-xs text-gray-500">
                  <span>Facil</span>
                  <span>Media</span>
                  <span>Dificil</span>
                </div>
              </div>
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-700">
                  Incluir soluciones
                </label>
                <select
                  value={data.profile.include_solutions || 'hints'}
                  onChange={(e) =>
                    updateProfile({ include_solutions: e.target.value as SolutionInclude })
                  }
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                >
                  <option value="yes">Si, completas</option>
                  <option value="hints">Solo pistas</option>
                  <option value="no">No incluir</option>
                </select>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* MCQ Configuration */}
      {data.generate_mcq && (
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base flex items-center gap-2">
              <HelpCircle className="h-5 w-5 text-purple-600" />
              Preguntas de Multiple Opcion
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-700">
                  Cantidad de preguntas
                </label>
                <input
                  type="number"
                  min="5"
                  max="30"
                  value={data.profile.mcq_count || 15}
                  onChange={(e) => updateProfile({ mcq_count: parseInt(e.target.value) })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                />
              </div>
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-700">Destino</label>
                <select
                  value={data.profile.mcq_destination || 'moodle'}
                  onChange={(e) =>
                    updateProfile({ mcq_destination: e.target.value as MCQDestination })
                  }
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                >
                  <option value="moodle">Moodle (GIFT format)</option>
                  <option value="google_forms">Google Forms</option>
                  <option value="paper">Papel / Impreso</option>
                </select>
              </div>
              <div className="space-y-2 sm:col-span-2">
                <label className="flex items-center gap-2 text-sm font-medium text-gray-700">
                  <input
                    type="checkbox"
                    checked={data.profile.mcq_include_justification ?? true}
                    onChange={(e) =>
                      updateProfile({ mcq_include_justification: e.target.checked })
                    }
                    className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                  />
                  Incluir justificacion de respuestas correctas
                </label>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Video Script Configuration */}
      {data.generate_video_script && (
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base flex items-center gap-2">
              <Video className="h-5 w-5 text-red-600" />
              Guion de Video
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-700">
                  Duracion (minutos)
                </label>
                <input
                  type="number"
                  min="3"
                  max="20"
                  value={data.profile.video_duration || 5}
                  onChange={(e) => updateProfile({ video_duration: parseInt(e.target.value) })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                />
              </div>
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-700">Tono</label>
                <select
                  value={data.profile.video_tone || 'approachable'}
                  onChange={(e) => updateProfile({ video_tone: e.target.value as VideoTone })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                >
                  <option value="formal">Formal</option>
                  <option value="approachable">Cercano</option>
                  <option value="motivational">Motivacional</option>
                </select>
              </div>
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-700">Enfoque</label>
                <select
                  value={data.profile.video_focus || 'conceptual'}
                  onChange={(e) => updateProfile({ video_focus: e.target.value as VideoFocus })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg"
                >
                  <option value="conceptual">Conceptual</option>
                  <option value="practical">Practico</option>
                  <option value="review">Repaso</option>
                </select>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Empty State */}
      {!data.generate_theory &&
        !data.generate_exercises &&
        !data.generate_mcq &&
        !data.generate_video_script && (
          <Card className="border-dashed">
            <CardContent className="py-12 text-center">
              <Sliders className="h-10 w-10 text-gray-300 mx-auto mb-3" />
              <p className="text-gray-500">
                Vuelve al paso anterior y selecciona al menos un producto para configurar.
              </p>
            </CardContent>
          </Card>
        )}
    </div>
  )
})