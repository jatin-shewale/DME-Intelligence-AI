import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus, Search, ExternalLink } from 'lucide-react'
import toast from 'react-hot-toast'
import api from '../../services/api'
import { Button, Card, EmptyState, ErrorState, LoadingState, PageHeader, StatusBadge } from '../../components/ui'

export default function CasesPage() {
  const [search, setSearch] = useState('')
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState({ patient_id: '', provider_id: '', case_number: '', equipment: '' })
  const queryClient = useQueryClient()
  const cases = useQuery({ queryKey: ['cases'], queryFn: () => api.get('/api/v1/cases').then((r) => r.data) })
  const patients = useQuery({ queryKey: ['patient-options'], queryFn: () => api.get('/api/v1/patients?page_size=100').then((r) => Array.isArray(r.data) ? r.data : r.data.items || []) })
  const providers = useQuery({ queryKey: ['provider-options'], queryFn: () => api.get('/api/v1/providers').then((r) => r.data) })

  const create = useMutation({
    mutationFn: (payload) => api.post('/api/v1/cases', {
      patient_id: payload.patient_id,
      provider_id: payload.provider_id || null,
      case_number: payload.case_number,
      data: { equipment: payload.equipment, synthetic: false },
    }),
    onSuccess: () => { toast.success('DME case created'); queryClient.invalidateQueries({ queryKey: ['cases'] }); setOpen(false) },
    onError: (error) => toast.error(error.response?.data?.detail || 'Could not create case'),
  })
  const startWorkflow = useMutation({
    mutationFn: (caseId) => api.post(`/api/v1/workflows/cases/${caseId}/start`),
    onSuccess: () => {
      toast.success('Workflow queued. OCR and configured LLM processing are running.')
      queryClient.invalidateQueries({ queryKey: ['cases'] })
      queryClient.invalidateQueries({ queryKey: ['reviews'] })
      queryClient.invalidateQueries({ queryKey: ['ai-processing'] })
      queryClient.invalidateQueries({ queryKey: ['workflows'] })
    },
    onError: (error) => toast.error(error.response?.data?.detail || 'Could not start workflow'),
  })

  if (cases.isLoading) return <LoadingState label="Loading DME cases..." />
  if (cases.isError) return <ErrorState error={cases.error} retry={cases.refetch} />
  const filtered = (cases.data || []).filter((item) => item.case_number?.toLowerCase().includes(search.toLowerCase()))
  return (
    <>
      <PageHeader title="DME Cases" description="Manage case lifecycle, documents and human-supervised workflow decisions." actions={<Button icon={<Plus size={16} />} onClick={() => setOpen(true)}>Create case</Button>} />
      <Card className="directory-toolbar"><div className="search-box"><Search size={17} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search case number" /></div></Card>
      <Card className="table-card">
        {filtered.length ? (
          <div className="table-scroll"><table className="data-table"><thead><tr><th>Case</th><th>Status</th><th>Equipment</th><th>Patient</th><th>Provider</th><th>Created</th><th /></tr></thead>
            <tbody>{filtered.map((item) => <tr key={item.id}>
              <td><strong>{item.case_number}</strong><small className="table-subtext">{item.id}</small></td>
              <td><StatusBadge status={item.status} /></td>
              <td>{item.data?.equipment || 'Not specified'}</td><td>{item.patient_id}</td><td>{item.provider_id || 'Unassigned'}</td>
              <td>{item.created_at ? new Date(item.created_at).toLocaleDateString() : '—'}</td>
              <td><div className="table-actions"><Button size="sm" variant="secondary" icon={<ExternalLink size={14} />} onClick={() => toast('Case detail view is available from the persisted record API.')}>Details</Button><Button size="sm" onClick={() => startWorkflow.mutate(item.id)} loading={startWorkflow.isPending}>Start workflow</Button></div></td>
            </tr>)}</tbody></table></div>
        ) : <EmptyState title="No DME cases" description="Create a case and associate it with a patient." />}
      </Card>
      {open && (
        <div className="modal-backdrop" onMouseDown={(event) => event.target === event.currentTarget && setOpen(false)}>
          <form className="modal" onSubmit={(event) => { event.preventDefault(); create.mutate(form) }}>
            <div className="modal-heading"><div><h2>Create DME case</h2><p>Case ownership and tenant scope are assigned server-side.</p></div><button type="button" className="modal-close" onClick={() => setOpen(false)}>×</button></div>
            <div className="form-grid">
              <label>Case number<input value={form.case_number} onChange={(event) => setForm({ ...form, case_number: event.target.value })} required /></label>
              <label>Requested equipment<input value={form.equipment} onChange={(event) => setForm({ ...form, equipment: event.target.value })} /></label>
              <label className="span-two">Patient<select value={form.patient_id} onChange={(event) => setForm({ ...form, patient_id: event.target.value })} required><option value="">Select patient</option>{(patients.data || []).map((item) => <option key={item.id} value={item.id}>{item.first_name} {item.last_name}</option>)}</select></label>
              <label className="span-two">Provider<select value={form.provider_id} onChange={(event) => setForm({ ...form, provider_id: event.target.value })}><option value="">Unassigned</option>{(providers.data || []).map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
            </div>
            <div className="modal-actions"><Button type="button" variant="secondary" onClick={() => setOpen(false)}>Cancel</Button><Button type="submit" loading={create.isPending}>Create</Button></div>
          </form>
        </div>
      )}
    </>
  )
}
