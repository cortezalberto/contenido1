/**
 * Cascading Select Component
 * Reusable dropdown with loading state and icon support
 */

import { memo } from 'react'
import { ChevronDown, Loader2 } from 'lucide-react'

export interface SelectOption {
  id: string
  name: string
  code?: string
}

export interface CascadingSelectProps {
  label: string
  icon: React.ReactNode
  options: SelectOption[]
  value: string | null
  onChange: (value: string | null) => void
  placeholder: string
  disabled?: boolean
  isLoading?: boolean
}

export const CascadingSelect = memo(function CascadingSelect({
  label,
  icon,
  options,
  value,
  onChange,
  placeholder,
  disabled,
  isLoading,
}: CascadingSelectProps) {
  return (
    <div className="space-y-1">
      <label className="flex items-center gap-2 text-sm font-medium text-gray-700">
        {icon}
        {label}
      </label>
      <div className="relative">
        <select
          value={value || ''}
          onChange={(e) => onChange(e.target.value || null)}
          disabled={disabled || isLoading}
          className="w-full px-3 py-2 pr-10 border border-gray-300 rounded-lg bg-white text-sm focus:ring-2 focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100 disabled:cursor-not-allowed appearance-none"
          aria-label={label}
        >
          <option value="">{placeholder}</option>
          {options.map((option) => (
            <option key={option.id} value={option.id}>
              {option.name} {option.code ? `(${option.code})` : ''}
            </option>
          ))}
        </select>
        <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none">
          {isLoading ? (
            <Loader2 className="h-4 w-4 animate-spin text-gray-400" />
          ) : (
            <ChevronDown className="h-4 w-4 text-gray-400" />
          )}
        </div>
      </div>
    </div>
  )
})