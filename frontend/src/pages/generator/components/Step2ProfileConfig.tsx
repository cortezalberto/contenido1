/**
 * Step 2: Profile Configuration Component
 * Configure pedagogical settings for content generation
 */

import { useState, memo } from 'react'
import { HelpCircle } from 'lucide-react'
import { Button, Modal } from '@/components/ui'
import type {
  WizardData,
  UnitProfileFormData,
  ExplanationStyle,
  PedagogicalApproach,
  ContentType,
  TheoryStyle,
} from '@/types'

// ============================================================================
// Props Interface
// ============================================================================

export interface Step2Props {
  data: WizardData
  onChange: (updates: Partial<WizardData>) => void
  subjectName?: string
  unitTitle?: string
  unitOrder?: number
}

// ============================================================================
// Criteria Guide Modal Content
// ============================================================================

function CriteriaGuideContent() {
  return (
    <div className="space-y-6 max-h-[70vh] overflow-y-auto pr-2">
      {/* Nivel de Explicacion */}
      <div className="border-b border-gray-200 pb-4">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <span className="w-2 h-2 bg-primary-500 rounded-full"></span>
          Nivel de Explicacion
        </h3>
        <p className="text-sm text-gray-600 mb-3">
          Determina la complejidad del vocabulario, la profundidad de los conceptos y el nivel de detalle en las explicaciones.
        </p>
        <ul className="space-y-2 text-sm">
          <li className="flex gap-2">
            <span className="font-medium text-green-600 min-w-[100px]">Basico:</span>
            <span className="text-gray-600">Ideal para principiantes. Usa vocabulario simple, analogias cotidianas y evita tecnicismos.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-yellow-600 min-w-[100px]">Intermedio:</span>
            <span className="text-gray-600">Para estudiantes con conocimientos previos. Balancea teoria con practica.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-red-600 min-w-[100px]">Avanzado:</span>
            <span className="text-gray-600">Para estudiantes experimentados. Usa terminologia especializada y profundiza en detalles tecnicos.</span>
          </li>
        </ul>
      </div>

      {/* Enfoque Pedagogico */}
      <div className="border-b border-gray-200 pb-4">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <span className="w-2 h-2 bg-primary-500 rounded-full"></span>
          Enfoque Pedagogico
        </h3>
        <p className="text-sm text-gray-600 mb-3">
          Define la metodologia de ensenanza y como se estructura el contenido.
        </p>
        <ul className="space-y-2 text-sm">
          <li className="flex gap-2">
            <span className="font-medium text-blue-600 min-w-[140px]">Paso a paso:</span>
            <span className="text-gray-600">Descompone temas complejos en pasos pequenos. Ideal para tutoriales.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-purple-600 min-w-[140px]">Teorico:</span>
            <span className="text-gray-600">Enfatiza fundamentos, principios y conceptos abstractos.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-orange-600 min-w-[140px]">Prep. examen:</span>
            <span className="text-gray-600">Orientado a evaluaciones. Resalta puntos clave y tips para examenes.</span>
          </li>
        </ul>
      </div>

      {/* Tipo de Contenido */}
      <div className="border-b border-gray-200 pb-4">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <span className="w-2 h-2 bg-primary-500 rounded-full"></span>
          Tipo de Contenido
        </h3>
        <p className="text-sm text-gray-600 mb-3">
          Indica si el material debe incluir codigo y ejemplos de programacion.
        </p>
        <ul className="space-y-2 text-sm">
          <li className="flex gap-2">
            <span className="font-medium text-gray-700 min-w-[120px]">Teorico:</span>
            <span className="text-gray-600">Solo conceptos y explicaciones textuales. Sin codigo.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-cyan-600 min-w-[120px]">Programacion:</span>
            <span className="text-gray-600">Enfocado en codigo. Incluye snippets y ejemplos ejecutables.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-indigo-600 min-w-[120px]">Mixto:</span>
            <span className="text-gray-600">Combina teoria con ejemplos practicos de codigo.</span>
          </li>
        </ul>
      </div>

      {/* Estilo de Teoria */}
      <div className="border-b border-gray-200 pb-4">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <span className="w-2 h-2 bg-primary-500 rounded-full"></span>
          Estilo de Teoria
        </h3>
        <ul className="space-y-2 text-sm">
          <li className="flex gap-2">
            <span className="font-medium text-slate-700 min-w-[150px]">Formal:</span>
            <span className="text-gray-600">Tono academico riguroso con estructura tradicional.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-emerald-600 min-w-[150px]">Didactico:</span>
            <span className="text-gray-600">Amigable y conversacional con analogias.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-amber-600 min-w-[150px]">Enfocado en ej.:</span>
            <span className="text-gray-600">Prioriza ejemplos sobre teoria.</span>
          </li>
        </ul>
      </div>

      {/* Extension de Teoria */}
      <div className="pb-2">
        <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
          <span className="w-2 h-2 bg-primary-500 rounded-full"></span>
          Extension de Teoria
        </h3>
        <ul className="space-y-2 text-sm">
          <li className="flex gap-2">
            <span className="font-medium text-gray-700 min-w-[100px]">5-10 pags:</span>
            <span className="text-gray-600">Resumen conciso. Bueno para repaso rapido.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-gray-700 min-w-[100px]">10-20 pags:</span>
            <span className="text-gray-600">Extension moderada. Ideal para la mayoria de unidades.</span>
          </li>
          <li className="flex gap-2">
            <span className="font-medium text-gray-700 min-w-[100px]">20-30 pags:</span>
            <span className="text-gray-600">Contenido extenso para temas complejos.</span>
          </li>
        </ul>
      </div>
    </div>
  )
}

// ============================================================================
// Main Component
// ============================================================================

export const Step2ProfileConfig = memo(function Step2ProfileConfig({
  data,
  onChange,
  subjectName,
  unitTitle,
  unitOrder,
}: Step2Props) {
  const [showCriteriaModal, setShowCriteriaModal] = useState(false)

  const updateProfile = (updates: Partial<UnitProfileFormData>) => {
    onChange({
      profile: { ...data.profile, ...updates },
    })
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <div className="flex flex-wrap items-baseline gap-2 mb-2">
            <h2 className="text-lg font-semibold text-gray-900">Perfil Pedagogico</h2>
            {subjectName && unitTitle && (
              <span className="text-lg font-semibold text-green-600">
                - {subjectName} / Unidad {unitOrder}: {unitTitle}
              </span>
            )}
          </div>
          <p className="text-sm text-gray-500">
            Configura el estilo de ensenanza y nivel de profundidad para el contenido generado.
          </p>
        </div>
        <Button
          variant="primary"
          size="sm"
          onClick={() => setShowCriteriaModal(true)}
          className="bg-green-600 hover:bg-green-700 text-white flex items-center gap-2"
        >
          <HelpCircle className="h-4 w-4" />
          Ver Criterios
        </Button>
      </div>

      {/* Criteria Guide Modal */}
      <Modal
        isOpen={showCriteriaModal}
        onClose={() => setShowCriteriaModal(false)}
        title="Guia de Criterios Pedagogicos"
        size="lg"
      >
        <CriteriaGuideContent />
        <div className="flex justify-end mt-4 pt-4 border-t border-gray-200">
          <Button variant="primary" onClick={() => setShowCriteriaModal(false)}>
            Entendido
          </Button>
        </div>
      </Modal>

      {/* Form Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Explanation Style */}
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-700">
            Nivel de Explicacion
          </label>
          <select
            value={data.profile.explanation_style || 'intermediate'}
            onChange={(e) => updateProfile({ explanation_style: e.target.value as ExplanationStyle })}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          >
            <option value="basic">Basico - Principiantes</option>
            <option value="intermediate">Intermedio - Estudiantes regulares</option>
            <option value="advanced">Avanzado - Estudiantes experimentados</option>
          </select>
          <p className="text-xs text-gray-500">
            Determina la complejidad del vocabulario y los conceptos explicados.
          </p>
        </div>

        {/* Pedagogical Approach */}
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-700">
            Enfoque Pedagogico
          </label>
          <select
            value={data.profile.pedagogical_approach || 'step_by_step'}
            onChange={(e) => updateProfile({ pedagogical_approach: e.target.value as PedagogicalApproach })}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          >
            <option value="step_by_step">Paso a paso - Gradual y detallado</option>
            <option value="theoretical">Teorico - Enfasis en fundamentos</option>
            <option value="exam_prep">Preparacion examen - Orientado a evaluacion</option>
          </select>
          <p className="text-xs text-gray-500">
            Define como se estructura la informacion para facilitar el aprendizaje.
          </p>
        </div>

        {/* Content Type */}
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-700">
            Tipo de Contenido
          </label>
          <select
            value={data.profile.content_type || 'mixed'}
            onChange={(e) => updateProfile({ content_type: e.target.value as ContentType })}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          >
            <option value="theoretical">Teorico - Solo conceptos</option>
            <option value="programming">Programacion - Con ejemplos de codigo</option>
            <option value="mixed">Mixto - Teoria con ejemplos practicos</option>
          </select>
          <p className="text-xs text-gray-500">
            Indica si el contenido debe incluir ejemplos de codigo.
          </p>
        </div>

        {/* Programming Language (conditional) */}
        {(data.profile.content_type === 'programming' || data.profile.content_type === 'mixed') && (
          <div className="space-y-2">
            <label className="block text-sm font-medium text-gray-700">
              Lenguaje de Programacion
            </label>
            <select
              value={data.profile.programming_language || 'python'}
              onChange={(e) => updateProfile({ programming_language: e.target.value as any })}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            >
              <option value="python">Python</option>
              <option value="java">Java</option>
              <option value="javascript">JavaScript</option>
              <option value="c">C</option>
              <option value="cpp">C++</option>
              <option value="csharp">C#</option>
              <option value="pseudocode">Pseudocodigo</option>
            </select>
          </div>
        )}

        {/* Theory Style */}
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-700">
            Estilo de Teoria
          </label>
          <select
            value={data.profile.theory_style || 'didactic'}
            onChange={(e) => updateProfile({ theory_style: e.target.value as TheoryStyle })}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          >
            <option value="formal">Formal - Academico riguroso</option>
            <option value="didactic">Didactico - Amigable y claro</option>
            <option value="examples_focused">Enfocado en ejemplos</option>
          </select>
        </div>

        {/* Theory Extension */}
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-700">
            Extension de Teoria (paginas aprox.)
          </label>
          <input
            type="range"
            min="5"
            max="30"
            value={data.profile.theory_extension || 10}
            onChange={(e) => updateProfile({ theory_extension: parseInt(e.target.value) })}
            className="w-full"
          />
          <div className="flex justify-between text-xs text-gray-500">
            <span>5 pags</span>
            <span className="font-medium">{data.profile.theory_extension || 10} paginas</span>
            <span>30 pags</span>
          </div>
        </div>
      </div>
    </div>
  )
})