import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search } from 'lucide-react'
import api from '../../services/api'
import { Card, EmptyState, ErrorState, LoadingState, PageHeader } from '../../components/ui'

export default function EquipmentPage() {
  const [search, setSearch] = useState('')
  const equipment = useQuery({ queryKey: ['equipment'], queryFn: () => api.get('/api/v1/equipment').then((r) => r.data) })
  const hcpcs = useQuery({ queryKey: ['hcpcs', search], queryFn: () => api.get(`/api/v1/equipment/hcpcs${search ? `?search=${encodeURIComponent(search)}` : ''}`).then((r) => r.data) })
  if (equipment.isLoading) return <LoadingState label="Loading equipment catalog..." />
  if (equipment.isError) return <ErrorState error={equipment.error} retry={equipment.refetch} />
  const items = hcpcs.data || equipment.data || []
  return (
    <>
      <PageHeader title="Equipment & HCPCS" description="Synthetic catalog results are clearly marked and require verification before policy use." />
      <Card className="directory-toolbar"><div className="search-box"><Search size={17} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search equipment or HCPCS code" /></div></Card>
      <Card className="table-card">
        {items.length ? <div className="table-scroll"><table className="data-table"><thead><tr><th>Equipment</th><th>Category</th><th>HCPCS</th><th>Catalog version</th><th>Data status</th></tr></thead><tbody>{items.map((item, index) => <tr key={item.id || index}><td><strong>{item.name}</strong></td><td>{item.category}</td><td><code>{item.hcpcs_code || '—'}</code></td><td>{item.catalog_version || 'synthetic-v1'}</td><td><span className="badge badge-warning">Synthetic / unverified</span></td></tr>)}</tbody></table></div> : <EmptyState title="No equipment matches" description="Try another equipment name or HCPCS code." />}
      </Card>
    </>
  )
}
