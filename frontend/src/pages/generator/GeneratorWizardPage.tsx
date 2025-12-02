/**
 * Generator Wizard Page - Refactored
 * Multi-step wizard for configuring and generating educational content
 *
 * Steps:
 * 1. Select Unit (cascading: university -> faculty -> career -> subject -> unit)
 * 2. Configure Unit Profile (pedagogical settings)
 * 3. Select Products (what to generate: theory, exercises, MCQ, video script)
 * 4. Fine-tune Configuration (per-artifact settings)
 * 5. Preview & Generate (review and start generation)
 * 6. Results (download and export options)
 */

import { useState, useMemo, useCallback, useEffect, lazy, Suspense } from 'react'
import { Loader2 } from 'lucide-react'
import { WizardContainer } from '@/components/wizard'
import { useSubjectUnits, useSubject, useUnitProfile, useUpsertUnitProfile } from '@/hooks'
import type { WizardData } from '@/types'
import { WIZARD_STEPS, DEFAULT_WIZARD_DATA } from './constants'
import { useGeneration } from './hooks'
import {
  ConfirmationModal,
  ProgressModal,
  ProfileSavedPopup,
} from './components'

// ============================================================================
// Lazy-loaded Step Components
// ============================================================================

const Step1UnitSelection = lazy(() =>
  import('./components/Step1UnitSelection').then((m) => ({ default: m.Step1UnitSelection }))
)
const Step2ProfileConfig = lazy(() =>
  import('./components/Step2ProfileConfig').then((m) => ({ default: m.Step2ProfileConfig }))
)
const Step3ProductSelection = lazy(() =>
  import('./components/Step3ProductSelection').then((m) => ({ default: m.Step3ProductSelection }))
)
const Step4FinetuneConfig = lazy(() =>
  import('./components/Step4FinetuneConfig').then((m) => ({ default: m.Step4FinetuneConfig }))
)
const Step5Preview = lazy(() =>
  import('./components/Step5Preview').then((m) => ({ default: m.Step5Preview }))
)
const Step6Results = lazy(() =>
  import('./components/Step6Results').then((m) => ({ default: m.Step6Results }))
)

// ============================================================================
// Loading Fallback
// ============================================================================

function StepLoadingFallback() {
  return (
    <div className="flex items-center justify-center py-12">
      <Loader2 className="h-8 w-8 animate-spin text-primary-500" />
    </div>
  )
}

// ============================================================================
// Main Component
// ============================================================================

export function GeneratorWizardPage() {
  // Core wizard state
  const [currentStep, setCurrentStep] = useState(1)
  const [wizardData, setWizardData] = useState<WizardData>(DEFAULT_WIZARD_DATA)

  // LLM credentials (transient - not persisted)
  const [llmProvider, setLlmProvider] = useState('')
  const [llmApiKey, setLlmApiKey] = useState('')

  // UI state
  const [showConfirmModal, setShowConfirmModal] = useState(false)
  const [showProfileSavedPopup, setShowProfileSavedPopup] = useState(false)

  // Generation hook
  const {
    isGenerating,
    generationComplete,
    generationProgress,
    generationError,
    generate,
  } = useGeneration()

  // Profile mutation for saving on step transition
  const upsertProfile = useUpsertUnitProfile()

  // Derived data queries
  const { data: units } = useSubjectUnits(wizardData.subject_id ?? undefined)
  const selectedUnit = useMemo(
    () => units?.find((u) => u.id === wizardData.unit_id),
    [units, wizardData.unit_id]
  )
  const { data: selectedSubject } = useSubject(wizardData.subject_id ?? undefined)
  const { data: existingProfile } = useUnitProfile(wizardData.unit_id ?? undefined)

  // Pre-fill profile from existing data when unit changes
  useEffect(() => {
    if (existingProfile) {
      setWizardData((prev) => ({
        ...prev,
        profile: {
          ...prev.profile,
          explanation_style: existingProfile.explanation_style || prev.profile.explanation_style,
          pedagogical_approach: existingProfile.pedagogical_approach || prev.profile.pedagogical_approach,
          content_type: existingProfile.content_type || prev.profile.content_type,
          programming_language: existingProfile.programming_language || prev.profile.programming_language,
          theory_depth: existingProfile.theory_depth || prev.profile.theory_depth,
          theory_extension: existingProfile.theory_extension ?? prev.profile.theory_extension,
          theory_style: existingProfile.theory_style || prev.profile.theory_style,
          exercise_count: existingProfile.exercise_count ?? prev.profile.exercise_count,
          exercise_types: existingProfile.exercise_types || prev.profile.exercise_types,
          exercise_difficulty: existingProfile.exercise_difficulty ?? prev.profile.exercise_difficulty,
          include_solutions: existingProfile.include_solutions || prev.profile.include_solutions,
          mcq_count: existingProfile.mcq_count ?? prev.profile.mcq_count,
          mcq_destination: existingProfile.mcq_destination || prev.profile.mcq_destination,
          mcq_include_justification: existingProfile.mcq_include_justification ?? prev.profile.mcq_include_justification,
          video_duration: existingProfile.video_duration ?? prev.profile.video_duration,
          video_tone: existingProfile.video_tone || prev.profile.video_tone,
          video_focus: existingProfile.video_focus || prev.profile.video_focus,
        },
      }))
    }
  }, [existingProfile])

  // Update wizard data handler
  const updateWizardData = useCallback((updates: Partial<WizardData>) => {
    setWizardData((prev) => ({ ...prev, ...updates }))
  }, [])

  // Validate if can proceed to next step
  const canProceed = useMemo(() => {
    switch (currentStep) {
      case 1:
        // Must have unit selected AND unit must have learning_context (not RED)
        return !!wizardData.unit_id && !!selectedUnit?.learning_context
      case 2:
        return true // Profile always has defaults
      case 3:
        // Theory/Tutorial is mandatory
        return wizardData.generate_theory
      case 4:
        return true
      case 5:
        // Must have valid LLM credentials and not be generating
        return !isGenerating && !!llmProvider && !!llmApiKey && llmApiKey.length >= 10
      case 6:
        return true
      default:
        return false
    }
  }, [currentStep, wizardData, isGenerating, selectedUnit, llmProvider, llmApiKey])

  // Handle step change - save profile when moving from step 2 to step 3
  const handleStepChange = useCallback(
    async (newStep: number) => {
      // Save profile when leaving step 2
      if (currentStep === 2 && newStep === 3 && wizardData.unit_id) {
        try {
          await upsertProfile.mutateAsync({
            unitId: wizardData.unit_id,
            data: wizardData.profile,
          })
          setShowProfileSavedPopup(true)
          setTimeout(() => setShowProfileSavedPopup(false), 5000)
        } catch (error) {
          console.error('Error saving profile:', error)
        }
      }
      setCurrentStep(newStep)
    },
    [currentStep, wizardData, upsertProfile]
  )

  // Handle generation confirmation
  const handleShowConfirmation = useCallback(() => {
    setShowConfirmModal(true)
  }, [])

  // Handle confirmed generation
  const handleConfirmedGenerate = useCallback(async () => {
    if (!wizardData.unit_id) return

    setShowConfirmModal(false)
    await generate(wizardData.unit_id, wizardData, llmProvider, llmApiKey)
    setCurrentStep(6)
  }, [wizardData, llmProvider, llmApiKey, generate])

  // Handle complete button click
  const handleComplete = useCallback(() => {
    if (currentStep === 5) {
      handleShowConfirmation()
    }
  }, [currentStep, handleShowConfirmation])

  // Render current step
  const renderStep = () => {
    switch (currentStep) {
      case 1:
        return <Step1UnitSelection data={wizardData} onChange={updateWizardData} />
      case 2:
        return (
          <Step2ProfileConfig
            data={wizardData}
            onChange={updateWizardData}
            subjectName={selectedSubject?.name}
            unitTitle={selectedUnit?.title}
            unitOrder={selectedUnit?.number}
          />
        )
      case 3:
        return <Step3ProductSelection data={wizardData} onChange={updateWizardData} />
      case 4:
        return <Step4FinetuneConfig data={wizardData} onChange={updateWizardData} />
      case 5:
        return (
          <Step5Preview
            data={wizardData}
            selectedUnit={selectedUnit}
            isGenerating={isGenerating}
            onGenerate={handleShowConfirmation}
            llmProvider={llmProvider}
            setLlmProvider={setLlmProvider}
            llmApiKey={llmApiKey}
            setLlmApiKey={setLlmApiKey}
          />
        )
      case 6:
        return <Step6Results generationComplete={generationComplete} />
      default:
        return null
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Asistente de Generacion</h1>
        <p className="text-gray-500 mt-1">
          Configura y genera contenido educativo paso a paso
        </p>
      </div>

      {/* Profile Saved Popup */}
      <ProfileSavedPopup
        isVisible={showProfileSavedPopup}
        onClose={() => setShowProfileSavedPopup(false)}
      />

      {/* Wizard */}
      <WizardContainer
        steps={WIZARD_STEPS}
        currentStep={currentStep}
        onStepChange={handleStepChange}
        onComplete={handleComplete}
        canProceed={canProceed}
        isCompleting={isGenerating}
        completeButtonText="Generar Contenido"
        showStepperOnMobile
      >
        <Suspense fallback={<StepLoadingFallback />}>
          {renderStep()}
        </Suspense>
      </WizardContainer>

      {/* Confirmation Modal */}
      <ConfirmationModal
        isOpen={showConfirmModal}
        onClose={() => setShowConfirmModal(false)}
        onConfirm={handleConfirmedGenerate}
        wizardData={wizardData}
        generationError={generationError}
      />

      {/* Generation Progress Modal */}
      <ProgressModal
        isOpen={isGenerating}
        wizardData={wizardData}
        progress={generationProgress}
      />
    </div>
  )
}

export default GeneratorWizardPage