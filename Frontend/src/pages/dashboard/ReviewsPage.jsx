import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import toast from 'react-hot-toast'
import api from '../../services/api'
import { Button, Card, EmptyState, ErrorState, LoadingState, PageHeader, StatusBadge } from '../../components/ui'

export default function ReviewsPage() {
  const [reason, setReason] = useState('')
  const qc = useQueryClient()
  const queue = useQuery({ queryKey: ['reviews'], queryFn: () => api.get('/api/v1/reviews/queue').then((r) => r.data) })
  const decide = useMutation({
    mutationFn: ({ id, decision }) => api.post(`/api/v1/reviews/${id}/decision`, { decision, reason }),
    onSuccess: (_, variables) => { toast.success(`Review ${variables.decision}`); qc.invalidateQueries({ queryKey: ['reviews'] }); qc.invalidateQueries({ queryKey: ['cases'] }); setReason('') },
    onError: (error) => toast.error(error.response?.data?.detail || 'Decision failed'),
  })
  if (queue.isLoading) return <LoadingState label="Loading review queue..." />
  if (queue.isError) return <ErrorState error={queue.error} retry={queue.refetch} />
  return (
    <>
      <PageHeader title="Human Review Queue" description="Consequential decisions require an authenticated reviewer identity and reason." />
      {(queue.data || []).length ? <div className="review-grid">{queue.data.map((review) => <Card key={review.id} className="review-card">
        <div className="review-card-header"><div><small>Review {review.id.slice(0, 8)}</small><h3>Case {review.case_id.slice(0, 8)}</h3></div><StatusBadge status={review.status} /></div>
        <div className="review-findings"><h4>AI workflow findings</h4><pre>{JSON.stringify(review.findings || {}, null, 2)}</pre></div>
        <label>Decision reason<textarea value={reason} onChange={(event) => setReason(event.target.value)} placeholder="Explain the human review decision" rows={3} /></label>
        <div className="review-actions"><Button variant="danger" onClick={() => decide.mutate({ id: review.id, decision: 'rejected' })} loading={decide.isPending}>Reject</Button><Button onClick={() => decide.mutate({ id: review.id, decision: 'approved' })} loading={decide.isPending}>Approve</Button></div>
      </Card>)}</div> : <Card><EmptyState title="Review queue is clear" description="New workflow interruptions and low-confidence findings will appear here." /></Card>}
    </>
  )
}
