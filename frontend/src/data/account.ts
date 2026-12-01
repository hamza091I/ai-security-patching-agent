// Things a person does to their own account: password, 2FA, data export, deletion.
import { api } from './api'

export const changePassword = (current_password: string, password: string) =>
  api('/auth/change-password/', { method: 'POST', body: { current_password, password } })
export const startTwoFactor = () => api<{ secret: string; qr: string }>('/auth/2fa/setup/')
export const confirmTwoFactor = (code: string) => api<{ backup_codes: string[] }>('/auth/2fa/setup/', { method: 'POST', body: { code } })
export const disableTwoFactor = (code: string) => api('/auth/2fa/disable/', { method: 'POST', body: { code } })
export const deleteAccount = (password: string) => api('/me/data/', { method: 'DELETE', body: { password } })
export const sendContact = (body: Record<string, string>) => api<{ message: string }>('/contact/', { method: 'POST', body })
export const verifyEmail = (token: string) => api('/auth/verify-email/', { method: 'POST', body: { token } })
export const acceptInvite = (token: string) => api('/team/invites/accept/', { method: 'POST', body: { token } })
