import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from './api'

export type Session = {
  authenticated: boolean
  user?: { id: number; email: string; name: string; two_factor: boolean; has_password: boolean; email_verified: boolean }
  workspace?: { id: number; name: string; slug: string; plan: string; role: 'OWNER' | 'ADMIN' | 'DEVELOPER' | 'VIEWER' } | null
  workspaces?: { id: number; name: string; role: string }[]
  needs_onboarding?: boolean
  sso?: string[]
  captcha_site_key?: string | null
}

export const useSession = () => useQuery({ queryKey: ['session'], queryFn: () => api<Session>('/auth/session/'), staleTime: 60_000 })

export function useCan(minimum: 'DEVELOPER' | 'ADMIN' | 'OWNER') {
  const role = useSession().data?.workspace?.role
  const rank = { VIEWER: 0, DEVELOPER: 1, ADMIN: 2, OWNER: 3 }
  return role ? rank[role] >= rank[minimum] : false
}

export const login = (body: { email: string; password: string; captcha?: string }) =>
  api<{ status: string; two_factor_required?: boolean; welcome_name?: string }>('/auth/login/', { method: 'POST', body })
export const loginWithCode = (code: string) => api<{ welcome_name: string }>('/auth/login/2fa/', { method: 'POST', body: { code } })
export const signup = (body: { name: string; email: string; password: string; invite?: string; captcha?: string }) =>
  api<{ needs_onboarding: boolean; email_verified: boolean; workspace: string | null }>('/auth/signup/', { method: 'POST', body })
export const requestReset = (email: string) => api('/auth/password-reset/', { method: 'POST', body: { email } })
export const confirmReset = (body: { uid: string; token: string; password: string }) =>
  api('/auth/password-reset/confirm/', { method: 'POST', body })

export function useLogout() {
  const client = useQueryClient()
  return useMutation({
    mutationFn: () => api('/auth/logout/', { method: 'POST' }),
    onSuccess: () => { client.clear(); window.location.assign('/login') },
  })
}

export function useSwitchWorkspace() {
  const client = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => api('/workspaces/switch/', { method: 'POST', body: { id } }),
    onSuccess: () => client.invalidateQueries(),
  })
}

export const resendVerification = () => api<{ message?: string; already_verified?: boolean }>('/auth/verify-email/resend/', { method: 'POST' })
