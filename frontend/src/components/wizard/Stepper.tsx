/**
 * Stepper Component
 * Visual stepper for multi-step wizard flows
 */

import { Check } from 'lucide-react'

export interface Step {
  number: number
  title: string
  description?: string
}

interface StepperProps {
  steps: Step[]
  currentStep: number
  onStepClick?: (step: number) => void
  allowNavigation?: boolean
}

export function Stepper({
  steps,
  currentStep,
  onStepClick,
  allowNavigation = false,
}: StepperProps) {
  const handleStepClick = (stepNumber: number) => {
    if (allowNavigation && onStepClick && stepNumber < currentStep) {
      onStepClick(stepNumber)
    }
  }

  return (
    <nav aria-label="Progress">
      <ol className="flex items-center">
        {steps.map((step, index) => {
          const isCompleted = step.number < currentStep
          const isCurrent = step.number === currentStep
          const isClickable = allowNavigation && step.number < currentStep

          return (
            <li
              key={step.number}
              className={`relative ${index !== steps.length - 1 ? 'pr-8 sm:pr-20 flex-1' : ''}`}
            >
              {/* Connector line */}
              {index !== steps.length - 1 && (
                <div
                  className="absolute top-4 left-7 -ml-px mt-0.5 h-0.5 w-full"
                  aria-hidden="true"
                >
                  <div
                    className={`h-full ${
                      isCompleted ? 'bg-primary-600' : 'bg-gray-200'
                    }`}
                  />
                </div>
              )}

              <button
                type="button"
                onClick={() => handleStepClick(step.number)}
                disabled={!isClickable}
                className={`group relative flex items-start ${
                  isClickable ? 'cursor-pointer' : 'cursor-default'
                }`}
              >
                <span className="flex h-9 items-center" aria-hidden="true">
                  <span
                    className={`relative z-10 flex h-8 w-8 items-center justify-center rounded-full ${
                      isCompleted
                        ? 'bg-primary-600 group-hover:bg-primary-700'
                        : isCurrent
                        ? 'border-2 border-primary-600 bg-white'
                        : 'border-2 border-gray-300 bg-white'
                    }`}
                  >
                    {isCompleted ? (
                      <Check className="h-5 w-5 text-white" />
                    ) : (
                      <span
                        className={`${
                          isCurrent ? 'text-primary-600' : 'text-gray-500'
                        } text-sm font-medium`}
                      >
                        {step.number}
                      </span>
                    )}
                  </span>
                </span>
                <span className="ml-3 flex min-w-0 flex-col">
                  <span
                    className={`text-sm font-medium ${
                      isCurrent ? 'text-primary-600' : 'text-gray-500'
                    }`}
                  >
                    {step.title}
                  </span>
                  {step.description && (
                    <span className="text-xs text-gray-400 hidden sm:block">
                      {step.description}
                    </span>
                  )}
                </span>
              </button>
            </li>
          )
        })}
      </ol>
    </nav>
  )
}

/**
 * Compact Stepper for mobile/narrow views
 */
interface CompactStepperProps {
  currentStep: number
  totalSteps: number
  currentTitle: string
}

export function CompactStepper({
  currentStep,
  totalSteps,
  currentTitle,
}: CompactStepperProps) {
  return (
    <div className="flex items-center justify-between">
      <div className="flex items-center gap-2">
        <span className="flex h-8 w-8 items-center justify-center rounded-full bg-primary-600 text-white text-sm font-medium">
          {currentStep}
        </span>
        <span className="text-sm font-medium text-gray-900">{currentTitle}</span>
      </div>
      <span className="text-sm text-gray-500">
        Paso {currentStep} de {totalSteps}
      </span>
    </div>
  )
}