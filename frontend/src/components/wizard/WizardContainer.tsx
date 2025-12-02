/**
 * Wizard Container Component
 * Main container for multi-step wizard with navigation
 */

import { ReactNode } from 'react'
import { ChevronLeft, ChevronRight } from 'lucide-react'
import { Button, Card, CardContent } from '@/components/ui'
import { Stepper, CompactStepper, Step } from './Stepper'

interface WizardContainerProps {
  steps: Step[]
  currentStep: number
  onStepChange: (step: number) => void
  children: ReactNode
  onComplete?: () => void
  isCompleting?: boolean
  canProceed?: boolean
  allowBackNavigation?: boolean
  completeButtonText?: string
  showStepperOnMobile?: boolean
}

export function WizardContainer({
  steps,
  currentStep,
  onStepChange,
  children,
  onComplete,
  isCompleting = false,
  canProceed = true,
  allowBackNavigation = true,
  completeButtonText = 'Finalizar',
  showStepperOnMobile = false,
}: WizardContainerProps) {
  const isFirstStep = currentStep === 1
  const isLastStep = currentStep === steps.length
  const currentStepData = steps.find((s) => s.number === currentStep)

  const handlePrevious = () => {
    if (!isFirstStep) {
      onStepChange(currentStep - 1)
    }
  }

  const handleNext = () => {
    if (isLastStep) {
      onComplete?.()
    } else {
      onStepChange(currentStep + 1)
    }
  }

  return (
    <div className="space-y-6">
      {/* Desktop Stepper */}
      <div className="hidden md:block">
        <Card>
          <CardContent className="py-4">
            <Stepper
              steps={steps}
              currentStep={currentStep}
              onStepClick={allowBackNavigation ? onStepChange : undefined}
              allowNavigation={allowBackNavigation}
            />
          </CardContent>
        </Card>
      </div>

      {/* Mobile Stepper */}
      <div className={`md:hidden ${showStepperOnMobile ? 'block' : 'hidden'}`}>
        <Card>
          <CardContent className="py-3">
            <CompactStepper
              currentStep={currentStep}
              totalSteps={steps.length}
              currentTitle={currentStepData?.title || ''}
            />
          </CardContent>
        </Card>
      </div>

      {/* Progress bar for mobile */}
      <div className="md:hidden">
        <div className="h-1 bg-gray-200 rounded-full overflow-hidden">
          <div
            className="h-full bg-primary-600 transition-all duration-300"
            style={{ width: `${(currentStep / steps.length) * 100}%` }}
          />
        </div>
        <p className="text-xs text-gray-500 mt-1 text-center">
          Paso {currentStep} de {steps.length}: {currentStepData?.title}
        </p>
      </div>

      {/* Step Content */}
      <div className="min-h-[400px]">{children}</div>

      {/* Navigation */}
      <Card>
        <CardContent className="py-4">
          <div className="flex items-center justify-between">
            <Button
              variant="outline"
              onClick={handlePrevious}
              disabled={isFirstStep || isCompleting}
            >
              <ChevronLeft className="h-4 w-4 mr-1" />
              Anterior
            </Button>

            <div className="hidden md:flex items-center gap-1 text-sm text-gray-500">
              {steps.map((step) => (
                <span
                  key={step.number}
                  className={`h-2 w-2 rounded-full ${
                    step.number === currentStep
                      ? 'bg-primary-600'
                      : step.number < currentStep
                      ? 'bg-primary-300'
                      : 'bg-gray-300'
                  }`}
                />
              ))}
            </div>

            <Button
              onClick={handleNext}
              disabled={!canProceed || isCompleting}
            >
              {isCompleting ? (
                'Procesando...'
              ) : isLastStep ? (
                completeButtonText
              ) : (
                <>
                  Siguiente
                  <ChevronRight className="h-4 w-4 ml-1" />
                </>
              )}
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}