/**
 * Pagination Hook
 * Reusable hook for managing pagination state with React Query
 */

import { useState, useCallback, useMemo } from 'react'
import { useSearchParams } from 'react-router-dom'
import type { PaginatedResponse } from '@/types'

// ============================================================================
// Types
// ============================================================================

export interface PaginationState {
  page: number
  size: number
}

export interface PaginationMeta {
  page: number
  size: number
  total: number
  pages: number
  hasNextPage: boolean
  hasPrevPage: boolean
}

export interface UsePaginationOptions {
  /** Default page size */
  defaultSize?: number
  /** Sync pagination state with URL search params */
  syncWithUrl?: boolean
  /** Key prefix for URL params (e.g., "subjects" -> "subjects_page", "subjects_size") */
  urlKeyPrefix?: string
}

export interface UsePaginationReturn {
  /** Current pagination state */
  pagination: PaginationState
  /** Go to specific page */
  setPage: (page: number) => void
  /** Change page size (resets to page 1) */
  setSize: (size: number) => void
  /** Go to next page */
  nextPage: () => void
  /** Go to previous page */
  prevPage: () => void
  /** Reset pagination to initial state */
  reset: () => void
  /** Calculate pagination meta from response */
  getMeta: (response: PaginatedResponse<unknown> | undefined) => PaginationMeta
  /** Query params object for API calls */
  queryParams: { page: number; size: number }
}

// ============================================================================
// Hook Implementation
// ============================================================================

/**
 * Reusable pagination hook with optional URL sync
 */
export function usePagination(options?: UsePaginationOptions): UsePaginationReturn {
  const { defaultSize = 20, syncWithUrl = false, urlKeyPrefix = '' } = options ?? {}

  const [searchParams, setSearchParams] = useSearchParams()

  // Build URL param keys
  const pageKey = urlKeyPrefix ? `${urlKeyPrefix}_page` : 'page'
  const sizeKey = urlKeyPrefix ? `${urlKeyPrefix}_size` : 'size'

  // Get initial values from URL or defaults
  const getInitialPage = (): number => {
    if (syncWithUrl) {
      const urlPage = searchParams.get(pageKey)
      return urlPage ? Math.max(1, parseInt(urlPage, 10)) : 1
    }
    return 1
  }

  const getInitialSize = (): number => {
    if (syncWithUrl) {
      const urlSize = searchParams.get(sizeKey)
      return urlSize ? Math.max(1, Math.min(100, parseInt(urlSize, 10))) : defaultSize
    }
    return defaultSize
  }

  // State
  const [page, setPageState] = useState(getInitialPage)
  const [size, setSizeState] = useState(getInitialSize)

  // Update URL params if syncWithUrl is enabled
  const updateUrlParams = useCallback(
    (newPage: number, newSize: number) => {
      if (!syncWithUrl) return

      setSearchParams(
        (prev) => {
          const newParams = new URLSearchParams(prev)

          if (newPage === 1) {
            newParams.delete(pageKey)
          } else {
            newParams.set(pageKey, String(newPage))
          }

          if (newSize === defaultSize) {
            newParams.delete(sizeKey)
          } else {
            newParams.set(sizeKey, String(newSize))
          }

          return newParams
        },
        { replace: true }
      )
    },
    [syncWithUrl, setSearchParams, pageKey, sizeKey, defaultSize]
  )

  // Page setter
  const setPage = useCallback(
    (newPage: number) => {
      const validPage = Math.max(1, newPage)
      setPageState(validPage)
      updateUrlParams(validPage, size)
    },
    [size, updateUrlParams]
  )

  // Size setter (resets to page 1)
  const setSize = useCallback(
    (newSize: number) => {
      const validSize = Math.max(1, Math.min(100, newSize))
      setSizeState(validSize)
      setPageState(1)
      updateUrlParams(1, validSize)
    },
    [updateUrlParams]
  )

  // Navigation helpers
  const nextPage = useCallback(() => {
    setPage(page + 1)
  }, [page, setPage])

  const prevPage = useCallback(() => {
    setPage(Math.max(1, page - 1))
  }, [page, setPage])

  // Reset to initial state
  const reset = useCallback(() => {
    setPageState(1)
    setSizeState(defaultSize)
    updateUrlParams(1, defaultSize)
  }, [defaultSize, updateUrlParams])

  // Calculate meta from response
  const getMeta = useCallback(
    (response: PaginatedResponse<unknown> | undefined): PaginationMeta => {
      if (!response) {
        return {
          page: 1,
          size: defaultSize,
          total: 0,
          pages: 0,
          hasNextPage: false,
          hasPrevPage: false,
        }
      }

      return {
        page: response.page,
        size: response.size,
        total: response.total,
        pages: response.pages,
        hasNextPage: response.page < response.pages,
        hasPrevPage: response.page > 1,
      }
    },
    [defaultSize]
  )

  // Memoized return values
  const pagination = useMemo(() => ({ page, size }), [page, size])
  const queryParams = useMemo(() => ({ page, size }), [page, size])

  return {
    pagination,
    setPage,
    setSize,
    nextPage,
    prevPage,
    reset,
    getMeta,
    queryParams,
  }
}

// ============================================================================
// Utility Functions
// ============================================================================

/**
 * Calculate pagination range for displaying page numbers
 */
export function getPaginationRange(
  currentPage: number,
  totalPages: number,
  maxVisible: number = 5
): (number | 'ellipsis')[] {
  if (totalPages <= maxVisible) {
    return Array.from({ length: totalPages }, (_, i) => i + 1)
  }

  const range: (number | 'ellipsis')[] = []
  const sidePages = Math.floor((maxVisible - 3) / 2) // -3 for first, last, and current

  // Always show first page
  range.push(1)

  // Calculate start and end of middle section
  let start = Math.max(2, currentPage - sidePages)
  let end = Math.min(totalPages - 1, currentPage + sidePages)

  // Adjust if we're near the beginning
  if (currentPage <= sidePages + 2) {
    end = Math.min(totalPages - 1, maxVisible - 2)
    start = 2
  }

  // Adjust if we're near the end
  if (currentPage >= totalPages - sidePages - 1) {
    start = Math.max(2, totalPages - maxVisible + 3)
    end = totalPages - 1
  }

  // Add ellipsis before middle section if needed
  if (start > 2) {
    range.push('ellipsis')
  }

  // Add middle pages
  for (let i = start; i <= end; i++) {
    range.push(i)
  }

  // Add ellipsis after middle section if needed
  if (end < totalPages - 1) {
    range.push('ellipsis')
  }

  // Always show last page
  if (totalPages > 1) {
    range.push(totalPages)
  }

  return range
}

/**
 * Format total items display text
 */
export function formatPaginationText(
  page: number,
  size: number,
  total: number,
  itemLabel: string = 'elementos'
): string {
  if (total === 0) {
    return `Sin ${itemLabel}`
  }

  const start = (page - 1) * size + 1
  const end = Math.min(page * size, total)

  return `Mostrando ${start}-${end} de ${total} ${itemLabel}`
}