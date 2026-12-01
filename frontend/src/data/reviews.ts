import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, newIdempotencyKey, Page } from './api'

export type Review = {
  id: number; status: 'DRAFT' | 'APPROVED' | 'REJECTED'; filename: string; prompt: string; proposed_patch: string
  original_code: string; changes: { cwe_id: string; title: string; description: string }[]
  regression_status: string; regression_result: Record<string, any>; requested_by: string | null
  decided_by: string | null; created_at: string
}

export const useReviews = (status: string) =>
  useQuery({ queryKey: ['reviews', status], queryFn: () => api<Page<Review>>(`/reviews/?status=${status}&page_size=50`) })

export function useRequestReview() {
  const client = useQueryClient()
  return useMutation({
    mutationFn: (body: { code: string; filename: string; scan_id?: number }) =>
      api<Review>('/reviews/', { method: 'POST', body, idempotencyKey: newIdempotencyKey() }),
    onSuccess: () => client.invalidateQueries({ queryKey: ['reviews'] }),
  })
}

export function useDecide() {
  const client = useQueryClient()
  return useMutation({
    mutationFn: ({ id, decision, note }: { id: number; decision: 'APPROVE' | 'REJECT'; note?: string }) =>
      api<Review>(`/reviews/${id}/`, { method: 'PATCH', body: { decision, note } }),
    onSuccess: () => client.invalidateQueries({ queryKey: ['reviews'] }),
  })
}
