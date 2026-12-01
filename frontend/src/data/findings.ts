import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, Page } from './api'

export type FindingRow = {
  id: number; scan_id: number; file: string; cwe_id: string; type: string; engine: string; language: string
  severity: string; status: string; line: number; description: string; recommendation: string; fix: string
  assigned_to: string | null; updated_at: string
}
export type FindingFilters = { q: string; severity: string; status: string; engine: string; page: number }

const query = (f: FindingFilters) =>
  new URLSearchParams({ q: f.q, severity: f.severity, status: f.status, engine: f.engine, page: String(f.page), page_size: '100' }).toString()

export const useFindings = (filters: FindingFilters) =>
  useQuery({ queryKey: ['findings', filters], queryFn: () => api<Page<FindingRow>>(`/findings/?${query(filters)}`), placeholderData: keepPreviousData })

// Optimistic update: the new status shows instantly and rolls back if the server says no.
export function useUpdateFinding(filters: FindingFilters) {
  const client = useQueryClient()
  const key = ['findings', filters]
  return useMutation({
    mutationFn: ({ id, status }: { id: number; status: string }) => api(`/findings/${id}/`, { method: 'PATCH', body: { status } }),
    onMutate: async ({ id, status }) => {
      await client.cancelQueries({ queryKey: key })
      const previous = client.getQueryData<Page<FindingRow>>(key)
      client.setQueryData<Page<FindingRow>>(key, (old) => old && { ...old, items: old.items.map((row) => (row.id === id ? { ...row, status } : row)) })
      return { previous }
    },
    onError: (_error, _vars, context) => context?.previous && client.setQueryData(key, context.previous),
    onSettled: () => client.invalidateQueries({ queryKey: ['overview'] }),
  })
}
