/**
 * Generator Wizard Components
 * Modular components for the multi-step content generation wizard
 */

// Common Components
export { CascadingSelect } from './CascadingSelect'
export type { SelectOption, CascadingSelectProps } from './CascadingSelect'

// Wizard Steps
export { Step1UnitSelection } from './Step1UnitSelection'
export type { Step1Props } from './Step1UnitSelection'

export { Step2ProfileConfig } from './Step2ProfileConfig'
export type { Step2Props } from './Step2ProfileConfig'

export { Step3ProductSelection } from './Step3ProductSelection'
export type { Step3Props } from './Step3ProductSelection'

export { Step4FinetuneConfig } from './Step4FinetuneConfig'
export type { Step4Props } from './Step4FinetuneConfig'

export { Step5Preview } from './Step5Preview'
export type { Step5Props } from './Step5Preview'

export { Step6Results } from './Step6Results'
export type { Step6Props } from './Step6Results'

// Generation UI
export {
  GenerationStatusBadge,
  ConfirmationModal,
  ProgressModal,
  ProfileSavedPopup,
} from './GenerationModals'