import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, newIdempotencyKey, Page } from './api'

export type Fix = { kind: 'exact' | 'pattern' | 'advice'; line: number; before: string; after: string; why: string }
export type Finding = {
  finding_id: string; cwe_id: string; type: string; engine: string; language: string; rule_id: string
  severity: 'critical' | 'high' | 'medium' | 'low' | 'info'; line_start: number; message: string
  recommendation: string; confidence: number; fix?: Fix; saved_id?: number; detected_by?: string[]
}
export type ScanResult = {
  scan_id: number; language: string; is_vulnerable: boolean; vulnerabilities: Finding[]; patched_code: string
  patch: { changes: { cwe_id: string; title: string; description: string }[] }
  engines: Record<string, number>; summary: { total_findings: number; duration_ms: number; severity_counts: Record<string, number> }
}
export type ScanRow = { id: number; filename: string; language: string; is_vulnerable: boolean; finding_count: number; duration_ms: number; project: string | null; created_at: string }

export function useRunScan() {
  const client = useQueryClient()
  return useMutation({
    // A fresh key per click: if the network retries the same request, the server runs it once.
    mutationFn: (body: { code: string; filename: string; engine: string }) =>
      api<ScanResult>('/scan/', { method: 'POST', body, idempotencyKey: newIdempotencyKey(), timeoutMs: 60000 }),
    onSuccess: () => {
      client.invalidateQueries({ queryKey: ['scans'] })
      client.invalidateQueries({ queryKey: ['overview'] })
      client.invalidateQueries({ queryKey: ['findings'] })
    },
  })
}

export const useScans = (page: number) =>
  useQuery({ queryKey: ['scans', page], queryFn: () => api<Page<ScanRow>>(`/scans/?page=${page}&page_size=20`), placeholderData: keepPreviousData })

export const useScan = (id: string) => useQuery({ queryKey: ['scan', id], queryFn: () => api(`/scans/${id}/`) })

export function useDeleteScan() {
  const client = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => api(`/scans/${id}/`, { method: 'DELETE' }),
    onSuccess: () => client.invalidateQueries({ queryKey: ['scans'] }),
  })
}
