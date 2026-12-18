import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus, Search } from 'lucide-react'
import toast from 'react-hot-toast'
import api from '../../services/api'
import { Button, Card, EmptyState, ErrorState, LoadingState, PageHeader, StatusBadge } from '../../components/ui'

export default function PoliciesPage() {
  const [search, setSearch] = useState('')
  const [open, setOpen] = useState(false)
  const [content, setContent] = useState('')
  const [title, setTitle] = useState('')
  const [synthetic, setSynthetic] = useState(true)
  const qc = useQueryClient()
  const policies = useQuery({ queryKey: ['policies'], queryFn: () => api.get('/api/v1/policies').then((r) => r.data) })
  const ingest = useMutation({
    mutationFn: () => api.post('/api/v1/policies/ingest', { title, content, synthetic_marked: synthetic, source_url: synthetic ? 'https://example.test/synthetic-policy' : null }),
    onSuccess: () => { toast.success('Policy fixture ingested'); qc.invalidateQueries({ queryKey: ['policies'] }); setOpen(false); setTitle(''); setContent('') },
    onError: (error) => toast.error(error.response?.data?.detail || 'Could not ingest policy'),
  })
  if (policies.isLoading) return <LoadingState label="Loading payer policies..." />
  if (policies.isError) return <ErrorState error={policies.error} retry={policies.refetch} />
  const filtered = (policies.data || []).filter((item) => item.title?.toLowerCase().includes(search.toLowerCase()))
  return (
    <>
      <PageHeader title="Payer Policy Knowledge Base" description="Versioned policy content with explicit verification and synthetic-data safeguards." actions={<Button icon={<Plus size={16} />} onClick={() => setOpen(true)}>Ingest policy</Button>} />
      <Card className="directory-toolbar"><div className="search-box"><Search size={17} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search policies" /></div></Card>
      <Card className="table-card">
        {filtered.length ? <div className="table-scroll"><table className="data-table"><thead><tr><th>Policy</th><th>Status</th><th>Version</th><th>Jurisdiction</th><th>Effective date</th><th>Source</th></tr></thead><tbody>{filtered.map((item) => <tr key={item.id}><td><strong>{item.title}</strong>{item.synthetic_marked && <small className="synthetic-label">Synthetic development fixture — not official policy</small>}</td><td><StatusBadge status={item.status} /></td><td>{item.version}</td><td>{item.jurisdiction || '—'}</td><td>{item.effective_date || '—'}</td><td>{item.source_url || 'Local upload'}</td></tr>)}</tbody></table></div> : <EmptyState title="No payer policies" description="Seeded synthetic policies remain available for development only." />}
      </Card>
      {open && <div className="modal-backdrop" onMouseDown={(event) => event.target === event.currentTarget && setOpen(false)}><form className="modal" onSubmit={(event) => { event.preventDefault(); ingest.mutate() }}>
        <div className="modal-heading"><div><h2>Ingest policy</h2><p>Synthetic content is not eligible for verification or publication.</p></div><button type="button" className="modal-close" onClick={() => setOpen(false)}>×</button></div>
        <div className="form-grid"><label className="span-two">Policy title<input value={title} onChange={(event) => setTitle(event.target.value)} required /></label><label className="span-two">Content<textarea rows={10} value={content} onChange={(event) => setContent(event.target.value)} required /></label><label className="span-two checkbox-label"><input type="checkbox" checked={synthetic} onChange={(event) => setSynthetic(event.target.checked)} /> Mark as synthetic development fixture</label></div>
        <div className="modal-actions"><Button type="button" variant="secondary" onClick={() => setOpen(false)}>Cancel</Button><Button type="submit" loading={ingest.isPending}>Ingest</Button></div>
      </form></div>}
    </>
  )
}
