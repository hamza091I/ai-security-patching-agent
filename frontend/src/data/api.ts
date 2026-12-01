// The one place that talks to the server. Adds the CSRF token, a timeout,
// JSON handling and turns server errors into a friendly ApiError.

export class ApiError extends Error {
  status: number
  code: string
  fields: Record<string, string>
  captchaRequired: boolean
  constructor(message: string, status: number, data: Record<string, unknown> = {}) {
    super(message)
    this.status = status
    this.code = String(data.code ?? 'error')
    this.fields = (data.fields as Record<string, string>) ?? {}
    this.captchaRequired = Boolean(data.captcha_required)
  }
}

export function csrfToken(): string {
  const cookie = document.cookie.split('; ').find((c) => c.startsWith('csrftoken=') || c.startsWith('__Host-csrftoken='))
  return cookie ? decodeURIComponent(cookie.split('=')[1]) : ''
}

type Options = { method?: string; body?: unknown; timeoutMs?: number; idempotencyKey?: string; signal?: AbortSignal }

export async function api<T = any>(path: string, options: Options = {}): Promise<T> {
  const { method = 'GET', body, timeoutMs = 20000, idempotencyKey, signal } = options
  const controller = new AbortController()
  const timer = window.setTimeout(() => controller.abort('timeout'), timeoutMs)
  signal?.addEventListener('abort', () => controller.abort(signal.reason))
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (method !== 'GET') headers['X-CSRFToken'] = csrfToken()
  if (idempotencyKey) headers['Idempotency-Key'] = idempotencyKey
  let response: Response
  try {
    response = await fetch(`/api/v1${path}`, {
      method, headers, credentials: 'same-origin', signal: controller.signal,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(controller.signal.aborted ? 'The server took too long. Check your connection and try again.' : "Can't reach Tarmeem. Check your connection.", 0)
  } finally {
    window.clearTimeout(timer)
  }
  if (response.status === 204) return undefined as T
  const data = await response.json().catch(() => ({}))
  if (!response.ok) throw new ApiError(data.message || 'Something went wrong. Please try again.', response.status, data)
  return data as T
}

export const newIdempotencyKey = () => crypto.randomUUID()

export type Page<T> = { page: number; page_size: number; total: number; pages: number; has_next: boolean; items: T[] }
