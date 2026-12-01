import { useQuery } from '@tanstack/react-query'
import { api, Page } from './api'

export type Overview = {
  workspace: { id: number; name: string; plan: string }
  stats: { open_findings: number; critical_findings: number; resolved_findings: number; scans: number; projects: number; members: number; queued_jobs: number }
  severity: Record<'critical' | 'high' | 'medium' | 'low', number>
  trend: { day: string; scans: number; vulnerable: number }[]
  recent_scans: { id: number; filename: string; language: string; is_vulnerable: boolean; finding_count: number; created_at: string }[]
}
export type Engine = {
  id: string; name: string; description: string; languages: string[]; rules: number; findings: number; open: number
  scans: number; last_seen: string | null; severity: Record<string, number>; top_cwes: { cwe_id: string; title: string; count: number }[]
}
export type AuditRow = { id: number; action: string; actor: string; metadata: Record<string, unknown>; ip: string | null; at: string }

export const useOverview = () => useQuery({ queryKey: ['overview'], queryFn: () => api<Overview>('/overview/') })
export const useEngines = (enabled = true) =>
  useQuery({ queryKey: ['engines'], queryFn: () => api<{ engines: Engine[]; total_rules: number }>('/engines/'), enabled })
export const useBenchmark = () => useQuery({ queryKey: ['benchmark'], queryFn: () => api('/benchmark/'), staleTime: 3600_000 })
export const useUsage = () => useQuery({ queryKey: ['usage'], queryFn: () => api('/usage/') })
export const useAuditLog = (page: number) =>
  useQuery({ queryKey: ['audit', page], queryFn: () => api<Page<AuditRow>>(`/audit-logs/?page=${page}&page_size=50`) })
