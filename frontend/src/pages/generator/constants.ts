/**
 * Generator Wizard Constants
 * Centralized configuration for the content generation wizard
 */

import type { Step } from '@/components/wizard'
import type { WizardData } from '@/types'

// ============================================================================
// Wizard Steps Configuration
// ============================================================================

export const WIZARD_STEPS: Step[] = [
  { number: 1, title: 'Seleccionar Unidad', description: 'Elige la unidad a configurar' },
  { number: 2, title: 'Perfil Pedagogico', description: 'Configura el estilo de ensenanza' },
  { number: 3, title: 'Productos', description: 'Que contenido generar' },
  { number: 4, title: 'Ajustes', description: 'Configura cada producto' },
  { number: 5, title: 'Vista Previa', description: 'Revisa y genera' },
  { number: 6, title: 'Resultados', description: 'Descarga y exporta' },
]

// ============================================================================
// Default Wizard Data
// ============================================================================

export const DEFAULT_WIZARD_DATA: WizardData = {
  university_id: null,
  faculty_id: null,
  career_id: null,
  subject_id: null,
  unit_id: null,
  profile: {
    explanation_style: 'intermediate',
    pedagogical_approach: 'step_by_step',
    content_type: 'mixed',
    theory_depth: 'intermediate',
    theory_extension: 10,
    theory_style: 'didactic',
    exercise_count: 20,
    exercise_types: 'mixed',
    exercise_difficulty: 2,
    include_solutions: 'hints',
    mcq_count: 15,
    mcq_destination: 'moodle',
    mcq_include_justification: true,
    video_duration: 5,
    video_tone: 'approachable',
    video_focus: 'conceptual',
  },
  generate_theory: true,
  generate_exercises: false,
  generate_mcq: false,
  generate_video_script: false,
  theory_config: {},
  exercises_config: {},
  mcq_config: {},
  video_config: {},
}

// ============================================================================
// Form Option Labels
// ============================================================================

export const EXPLANATION_STYLE_OPTIONS = [
  { value: 'basic', label: 'Basico', description: 'Explicaciones simples y directas' },
  { value: 'intermediate', label: 'Intermedio', description: 'Balance entre teoria y practica' },
  { value: 'advanced', label: 'Avanzado', description: 'Profundidad tecnica y conceptual' },
] as const

export const PEDAGOGICAL_APPROACH_OPTIONS = [
  { value: 'step_by_step', label: 'Paso a Paso', description: 'Construccion gradual del conocimiento' },
  { value: 'problem_based', label: 'Basado en Problemas', description: 'Aprendizaje a traves de casos' },
  { value: 'conceptual', label: 'Conceptual', description: 'Enfasis en teoria y fundamentos' },
  { value: 'practical', label: 'Practico', description: 'Enfoque en aplicaciones reales' },
] as const

export const CONTENT_TYPE_OPTIONS = [
  { value: 'theoretical', label: 'Teorico', description: 'Enfasis en conceptos' },
  { value: 'practical', label: 'Practico', description: 'Enfasis en ejercicios' },
  { value: 'mixed', label: 'Mixto', description: 'Balance entre ambos' },
] as const

export const THEORY_STYLE_OPTIONS = [
  { value: 'formal', label: 'Formal', description: 'Estilo academico tradicional' },
  { value: 'didactic', label: 'Didactico', description: 'Explicaciones paso a paso' },
  { value: 'examples_focused', label: 'Ejemplos', description: 'Enfocado en casos practicos' },
] as const

export const EXERCISE_TYPE_OPTIONS = [
  { value: 'conceptual', label: 'Conceptuales', description: 'Ejercicios teoricos' },
  { value: 'coding', label: 'Programacion', description: 'Ejercicios de codigo' },
  { value: 'mixed', label: 'Mixtos', description: 'Ambos tipos' },
] as const

export const SOLUTION_INCLUDE_OPTIONS = [
  { value: 'yes', label: 'Completas', description: 'Incluir soluciones detalladas' },
  { value: 'hints', label: 'Pistas', description: 'Solo pistas progresivas' },
  { value: 'no', label: 'Sin soluciones', description: 'No incluir soluciones' },
] as const

export const MCQ_DESTINATION_OPTIONS = [
  { value: 'moodle', label: 'Moodle', description: 'Formato GIFT para Moodle' },
  { value: 'google_forms', label: 'Google Forms', description: 'Para importar en Forms' },
  { value: 'paper', label: 'Papel', description: 'Para impresion' },
] as const

export const VIDEO_TONE_OPTIONS = [
  { value: 'formal', label: 'Formal', description: 'Tono academico' },
  { value: 'approachable', label: 'Cercano', description: 'Tono accesible' },
  { value: 'motivational', label: 'Motivacional', description: 'Tono entusiasta' },
] as const

export const VIDEO_FOCUS_OPTIONS = [
  { value: 'conceptual', label: 'Conceptual', description: 'Explicacion de conceptos' },
  { value: 'practical', label: 'Practico', description: 'Demostraciones y ejemplos' },
  { value: 'review', label: 'Repaso', description: 'Resumen de puntos clave' },
] as const

// ============================================================================
// LLM Provider Options
// ============================================================================

export const LLM_PROVIDER_OPTIONS = [
  { value: 'openai', label: 'OpenAI (GPT-4o)', description: 'Modelo de OpenAI' },
  { value: 'anthropic', label: 'Anthropic (Claude)', description: 'Modelo Claude de Anthropic' },
  { value: 'gemini', label: 'Google (Gemini)', description: 'Modelo Gemini de Google' },
] as const