import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Users, FolderHeart, FileText, ClipboardCheck, AlertTriangle, CheckCircle2, XCircle } from 'lucide-react'
import { Area, AreaChart, Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import api from '../../services/api'
import { Card, EmptyState, ErrorState, LoadingState, PageHeader, StatCard, StatusBadge } from '../../components/ui'

async function fetchCollection(url) {
  const response = await api.get(url)
  return Array.isArray(response.data) ? response.data : response.data.items || []
}

export default function OverviewPage() {
  const patients = useQuery({ queryKey: ['patients'], queryFn: () => fetchCollection('/api/v1/patients') })
  const cases = useQuery({ queryKey: ['cases'], queryFn: () => fetchCollection('/api/v1/cases') })
  const documents = useQuery({ queryKey: ['documents'], queryFn: () => fetchCollection('/api/v1/documents') })
  const reviews = useQuery({ queryKey: ['reviews'], queryFn: () => fetchCollection('/api/v1/reviews/queue') })

  const loading = [patients, cases, documents, reviews].some((query) => query.isLoading)
  const error = [patients, cases, documents, reviews].find((query) => query.isError)
  if (loading) return <LoadingState label="Loading workspace data..." />
  if (error) return <ErrorState error={error.error} retry={() => [patients, cases, documents, reviews].forEach((query) => query.refetch())} />

  const caseItems = cases.data || []
  const statusCounts = caseItems.reduce((counts, item) => {
    counts[item.status || 'not_started'] = (counts[item.status || 'not_started'] || 0) + 1
    return counts
  }, {})
  const statusChart = Object.entries(statusCounts).map(([name, value]) => ({ name: name.replaceAll('_', ' '), value }))
  const documentItems = documents.data || []
  const documentStatus = documentItems.reduce((counts, item) => {
    counts[item.status || 'uploaded'] = (counts[item.status || 'uploaded'] || 0) + 1
    return counts
  }, {})
  const documentChart = Object.entries(documentStatus).map(([name, value]) => ({ name, value }))
  const recentCases = [...caseItems].sort((a, b) => String(b.created_at || '').localeCompare(String(a.created_at || ''))).slice(0, 6)

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <PageHeader title="Overview" description="Live operational view from your persisted DME workspace." />
      <section className="stat-grid">
        <StatCard label="Patients" value={patients.data?.length || 0} icon={Users} tone="blue" />
        <StatCard label="Active DME cases" value={caseItems.filter((item) => !['approved', 'rejected'].includes(item.status)).length} icon={FolderHeart} tone="teal" />
        <StatCard label="Documents" value={documentItems.length} icon={FileText} tone="purple" />
        <StatCard label="Pending reviews" value={reviews.data?.length || 0} icon={ClipboardCheck} tone="amber" />
      </section>
      <section className="overview-status-grid">
        <Card animate><span className="status-summary-icon success"><CheckCircle2 size={18} /></span><div><small>Ready for human approval</small><strong>{statusCounts.ready_for_human_approval || 0}</strong></div></Card>
        <Card animate><span className="status-summary-icon warning"><AlertTriangle size={18} /></span><div><small>Needs information</small><strong>{statusCounts.needs_information || 0}</strong></div></Card>
        <Card animate><span className="status-summary-icon danger"><XCircle size={18} /></span><div><small>Processing failures</small><strong>{documentStatus.failed || 0}</strong></div></Card>
      </section>
      <section className="chart-grid">
        <Card className="chart-card">
          <div className="card-heading"><div><h3>Case status</h3><p>Persisted case distribution</p></div></div>
          {statusChart.length ? (
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={statusChart}><CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis dataKey="name" tickLine={false} axisLine={false} /><YAxis allowDecimals={false} tickLine={false} axisLine={false} /><Tooltip /><Bar dataKey="value" fill="#356AE6" radius={[6, 6, 0, 0]} /></BarChart>
            </ResponsiveContainer>
          ) : <EmptyState title="No cases yet" description="Create a DME case to begin tracking its workflow." />}
        </Card>
        <Card className="chart-card">
          <div className="card-heading"><div><h3>Document status</h3><p>Upload and processing state</p></div></div>
          {documentChart.length ? (
            <ResponsiveContainer width="100%" height={260}>
              <AreaChart data={documentChart}><CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis dataKey="name" tickLine={false} axisLine={false} /><YAxis allowDecimals={false} tickLine={false} axisLine={false} /><Tooltip /><Area type="monotone" dataKey="value" stroke="#14B8A6" fill="#14B8A6" fillOpacity={0.12} /></AreaChart>
            </ResponsiveContainer>
          ) : <EmptyState title="No documents" description="Upload a document to see processing status." />}
        </Card>
      </section>
      <Card className="table-card">
        <div className="card-heading"><div><h3>Recent DME cases</h3><p>Latest persisted case records</p></div></div>
        {recentCases.length ? (
          <div className="table-scroll">
            <table className="data-table"><thead><tr><th>Case</th><th>Status</th><th>Patient</th><th>Provider</th><th>Created</th></tr></thead>
              <tbody>{recentCases.map((item) => <tr key={item.id}><td><strong>{item.case_number}</strong></td><td><StatusBadge status={item.status} /></td><td>{item.patient_id}</td><td>{item.provider_id || 'Unassigned'}</td><td>{item.created_at ? new Date(item.created_at).toLocaleDateString() : '—'}</td></tr>)}</tbody>
            </table>
          </div>
        ) : <EmptyState title="No DME cases" description="Create the first synthetic or real case in this organization." />}
      </Card>
    </motion.div>
  )
}
