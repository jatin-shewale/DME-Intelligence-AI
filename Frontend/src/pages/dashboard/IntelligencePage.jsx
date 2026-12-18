import { useQuery } from '@tanstack/react-query'
import { Activity, BrainCircuit, BookOpen, ClipboardCheck, FileText, Scale, ShieldCheck } from 'lucide-react'
import api from '../../services/api'
import { Card, EmptyState, ErrorState, LoadingState, PageHeader, StatusBadge } from '../../components/ui'

const definitions = {
  'ai-processing': { title: 'AI Processing', description: 'Coordination status for document and workflow intelligence.', icon: BrainCircuit },
  'clinical-evidence': { title: 'Clinical Evidence', description: 'Trace evidence status separately from clinical interpretation.', icon: Activity },
  workflows: { title: 'AI Workflows', description: 'Persisted workflow executions and human-review checkpoints.', icon: Scale },
  reports: { title: 'Reports', description: 'Export traceable human-supervised assessment reports.', icon: FileText },
  analytics: { title: 'Analytics', description: 'Real organization data used for operational trends.', icon: Activity },
  audit: { title: 'Audit Logs', description: 'Security and consequential activity in the organization.', icon: ShieldCheck },
  settings: { title: 'Settings', description: 'Organization identity and provider configuration status.', icon: ClipboardCheck },
  integrations: { title: 'Integrations', description: 'Provider health and configuration without exposed credentials.', icon: BookOpen },
}

export default function IntelligencePage({ module }) {
  const config = definitions[module] || definitions['ai-processing']
  const query = useQuery({
    queryKey: [module],
    queryFn: async () => {
      if (module === 'audit') return api.get('/api/v1/audit/events').then((r) => r.data)
      if (module === 'ai-processing' || module === 'workflows') return api.get('/api/v1/workflows').then((r) => r.data)
      if (module === 'analytics') return api.get('/api/v1/cases').then((r) => r.data)
      if (module === 'settings' || module === 'integrations') return api.get('/api/v1/health/providers').then((r) => [r.data])
      return api.get('/api/v1/cases').then((r) => r.data)
    },
    refetchInterval: module === 'ai-processing' || module === 'workflows' ? 2500 : false,
  })
  if (query.isLoading) return <LoadingState label={`Loading ${config.title}...`} />
  if (query.isError) return <ErrorState error={query.error} retry={query.refetch} />
  const Icon = config.icon
  if (module === 'ai-processing' || module === 'workflows') {
    const executions = query.data || []
    return (
      <>
        <PageHeader title={config.title} description="Live persisted workflow execution status. Processing runs document OCR, configured LLM analysis, and verified-policy retrieval." />
        <Card className="table-card">
          {executions.length ? (
            <div className="table-scroll">
              <table className="data-table">
                <thead><tr><th>Execution</th><th>Case</th><th>Status</th><th>Current stage</th><th>Assessment</th><th>Failure</th></tr></thead>
                <tbody>{executions.map((item) => (
                  <tr key={item.id}>
                    <td><strong>{item.id.slice(0, 8)}</strong><small className="table-subtext">{item.created_at ? new Date(item.created_at).toLocaleString() : ''}</small></td>
                    <td>{item.case_id}</td>
                    <td><StatusBadge status={item.status} /></td>
                    <td>{item.current_node || '—'}</td>
                    <td>{item.state_json?.assessment?.assessment_status || item.state_json?.stage || '—'}</td>
                    <td className="workflow-error">{item.error || '—'}</td>
                  </tr>
                ))}</tbody>
              </table>
            </div>
          ) : <EmptyState title="No workflow executions" description="Upload source documents to a case, then start its workflow. No sample execution data is shown." />}
        </Card>
      </>
    )
  }
  return (
    <>
      <PageHeader title={config.title} description={config.description} />
      {module === 'settings' || module === 'integrations' ? (
        <div className="provider-grid">{Object.entries(query.data?.[0] || {}).map(([name, value]) => <Card key={name} className="provider-card"><div className="provider-icon"><Icon size={18} /></div><div><h3>{name}</h3><StatusBadge status={typeof value === 'object' ? value.status : String(value)} /></div></Card>)}</div>
      ) : (query.data || []).length ? (
        <Card className="table-card"><div className="table-scroll"><table className="data-table"><thead><tr><th>Record</th><th>Status</th><th>Details</th></tr></thead><tbody>{query.data.slice(0, 50).map((item) => <tr key={item.id}><td><strong>{item.case_number || item.action || item.id}</strong></td><td><StatusBadge status={item.status || item.resource_type || 'Recorded'} /></td><td>{item.resource_id || item.current_node || item.details?.summary || '—'}</td></tr>)}</tbody></table></div></Card>
      ) : <Card><EmptyState title={`No ${config.title.toLowerCase()} records`} description="Persisted activity will appear here after an API operation." /></Card>}
    </>
  )
}
