import { QueryClient } from '@tanstack/react-query'
import { ApiError } from './api'

// Shared cache: identical requests made at the same time are sent once,
// and data stays fresh for 30s so moving between pages doesn't refetch.
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      gcTime: 5 * 60_000,
      refetchOnWindowFocus: false,
      // Retry network blips with exponential backoff, but never 4xx answers.
      retry: (count, error) => !(error instanceof ApiError && error.status >= 400 && error.status < 500) && count < 2,
      retryDelay: (attempt) => Math.min(1000 * 2 ** attempt, 8000),
    },
    mutations: { retry: false },
  },
})
