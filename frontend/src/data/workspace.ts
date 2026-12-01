// Team, projects, API keys, integrations: the workspace settings screens.
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, Page } from './api'

export type Member = { user_id: number; email: string; name: string; role: string; joined_at: string }
export type Project = { id: number; name: string; slug: string; repository_url: string; default_branch: string; scan_count: number; open_findings: number }
export type ApiKey = { prefix: string; name: string; revoked: boolean; created_at: string; last_used_at: string | null; token?: string }
export type Integration = { id: number; provider: string; status: string; repository_url: string; default_branch: string; oauth_status: string; events_count: number; last_event_status: string | null; webhook_url: string; webhook_ready: boolean }

function useSave<T>(keys: string[][], fn: (input: T) => Promise<any>) {
  const client = useQueryClient()
  return useMutation({ mutationFn: fn, onSuccess: () => keys.forEach((queryKey) => client.invalidateQueries({ queryKey })) })
}

export const createWorkspace = (body: { name: string; invites: { email: string; role: string }[] }) =>
  api('/workspaces/', { method: 'POST', body })

export const useTeam = () => useQuery({ queryKey: ['team'], queryFn: () => api<Page<Member> & { pending_invites: { id: number; email: string; role: string }[] }>('/team/') })
export const useInvite = () => useSave([['team']], (body: { email: string; role: string }) => api('/team/', { method: 'POST', body }))
export const useChangeRole = () => useSave([['team']], ({ id, role }: { id: number; role: string }) => api(`/team/${id}/`, { method: 'PATCH', body: { role } }))
export const useRemoveMember = () => useSave([['team']], (id: number) => api(`/team/${id}/`, { method: 'DELETE' }))

export const useProjects = () => useQuery({ queryKey: ['projects'], queryFn: () => api<Page<Project>>('/projects/?page_size=100') })
export const useCreateProject = () => useSave([['projects']], (body: { name: string; repository_url: string }) => api('/projects/', { method: 'POST', body }))
export const useDeleteProject = () => useSave([['projects']], (id: number) => api(`/projects/${id}/`, { method: 'DELETE' }))

export const useKeys = () => useQuery({ queryKey: ['keys'], queryFn: () => api<Page<ApiKey>>('/api-keys/') })
export const useCreateKey = () => useSave([['keys']], (name: string) => api<{ api_key: ApiKey }>('/api-keys/', { method: 'POST', body: { name } }))
export const useKeyAction = () => useSave([['keys']], ({ prefix, action }: { prefix: string; action: 'revoke' | 'rotate' }) =>
  api<{ api_key?: ApiKey }>(`/api-keys/${prefix}/${action}/`, { method: 'POST' }))

export const useIntegrations = () => useQuery({ queryKey: ['integrations'], queryFn: () => api<Page<Integration>>('/integrations/') })
export const useAddIntegration = () => useSave([['integrations'], ['projects']], (body: { provider: string; repository_url: string; default_branch: string }) =>
  api('/integrations/', { method: 'POST', body }))
export const startOAuth = (id: number) => api<{ authorization_url: string }>(`/integrations/${id}/oauth/start/`)
export const useSync = () => useSave([['integrations']], (id: number) => api(`/integrations/${id}/sync/`, { method: 'POST', body: {} }))
