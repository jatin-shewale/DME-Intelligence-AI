import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus, Search } from 'lucide-react'
import toast from 'react-hot-toast'
import api from '../../services/api'
import { Button, Card, EmptyState, ErrorState, LoadingState, PageHeader } from '../../components/ui'

export default function DirectoryPage({ type }) {
  const isPatient = type === 'patients'
  const [search, setSearch] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [form, setForm] = useState(isPatient
    ? { first_name: '', last_name: '', date_of_birth: '', phone: '', member_id: '' }
    : { name: '', npi: '', organization_name: '', specialty: '' })
  const queryClient = useQueryClient()
  const query = useQuery({
    queryKey: [type, search],
    queryFn: async () => {
      const url = `/api/v1/${type}${isPatient && search ? `?search=${encodeURIComponent(search)}&page_size=100` : ''}`
      const response = await api.get(url)
      return Array.isArray(response.data) ? response.data : response.data.items || []
    },
  })
  const create = useMutation({
    mutationFn: (payload) => api.post(`/api/v1/${type}`, payload),
    onSuccess: () => {
      toast.success(`${isPatient ? 'Patient' : 'Provider'} created`)
      queryClient.invalidateQueries({ queryKey: [type] })
      setModalOpen(false)
    },
    onError: (error) => toast.error(error.response?.data?.detail || 'Could not create record'),
  })

  const updateForm = (event) => setForm((value) => ({ ...value, [event.target.name]: event.target.value }))
  if (query.isLoading) return <LoadingState label={`Loading ${type}...`} />
  if (query.isError) return <ErrorState error={query.error} retry={query.refetch} />

  return (
    <>
      <PageHeader
        title={isPatient ? 'Patients' : 'Providers'}
        description={isPatient ? 'Manage patient identities and organization-scoped records.' : 'Manage prescribers, organizations and validated NPI details.'}
        actions={<Button icon={<Plus size={16} />} onClick={() => setModalOpen(true)}>Add {isPatient ? 'patient' : 'provider'}</Button>}
      />
      <Card className="directory-toolbar">
        <div className="search-box"><Search size={17} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder={`Search ${type}`} /></div>
      </Card>
      <Card className="table-card">
        {query.data?.length ? (
          <div className="table-scroll">
            <table className="data-table"><thead><tr>
              <th>{isPatient ? 'Patient' : 'Provider'}</th>
              {isPatient ? <><th>Date of birth</th><th>Member ID</th><th>Phone</th></> : <><th>NPI</th><th>Organization</th><th>Specialty</th></>}
            </tr></thead>
              <tbody>{query.data.map((item) => (
                <tr key={item.id}>
                  <td><strong>{isPatient ? `${item.first_name} ${item.last_name}` : item.name}</strong><small className="table-subtext">{item.id}</small></td>
                  {isPatient ? <><td>{item.date_of_birth || '—'}</td><td>{item.member_id || '—'}</td><td>{item.phone || '—'}</td></> : <><td>{item.npi || 'Unverified'}</td><td>{item.organization_name || '—'}</td><td>{item.specialty || '—'}</td></>}
                </tr>
              ))}</tbody>
            </table>
          </div>
        ) : <EmptyState title={`No ${type}`} description={`Create the first ${isPatient ? 'patient' : 'provider'} in this organization.`} />}
      </Card>

      {modalOpen && (
        <div className="modal-backdrop" role="presentation" onMouseDown={(event) => event.target === event.currentTarget && setModalOpen(false)}>
          <form className="modal" onSubmit={(event) => { event.preventDefault(); create.mutate(form) }}>
            <div className="modal-heading"><div><h2>Create {isPatient ? 'patient' : 'provider'}</h2><p>Record saved only within the authenticated organization.</p></div><button type="button" className="modal-close" onClick={() => setModalOpen(false)}>×</button></div>
            <div className="form-grid">
              {isPatient ? <>
                <label>First name<input name="first_name" value={form.first_name} onChange={updateForm} required /></label>
                <label>Last name<input name="last_name" value={form.last_name} onChange={updateForm} required /></label>
                <label>Date of birth<input name="date_of_birth" value={form.date_of_birth} onChange={updateForm} placeholder="YYYY-MM-DD" /></label>
                <label>Phone<input name="phone" value={form.phone} onChange={updateForm} /></label>
                <label className="span-two">Member ID<input name="member_id" value={form.member_id} onChange={updateForm} /></label>
              </> : <>
                <label className="span-two">Provider name<input name="name" value={form.name} onChange={updateForm} required /></label>
                <label>NPI<input name="npi" value={form.npi} onChange={updateForm} maxLength={10} /></label>
                <label>Specialty<input name="specialty" value={form.specialty} onChange={updateForm} /></label>
                <label className="span-two">Organization<input name="organization_name" value={form.organization_name} onChange={updateForm} /></label>
              </>}
            </div>
            <div className="modal-actions"><Button type="button" variant="secondary" onClick={() => setModalOpen(false)}>Cancel</Button><Button type="submit" loading={create.isPending}>Create</Button></div>
          </form>
        </div>
      )}
    </>
  )
}
