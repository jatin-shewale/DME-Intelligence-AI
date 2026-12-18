import { useCallback, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useDropzone } from 'react-dropzone'
import { Download, RefreshCw, UploadCloud } from 'lucide-react'
import toast from 'react-hot-toast'
import api from '../../services/api'
import { Button, Card, EmptyState, ErrorState, LoadingState, PageHeader, StatusBadge } from '../../components/ui'

export default function DocumentsPage() {
  const [caseId, setCaseId] = useState('')
  const queryClient = useQueryClient()
  const documents = useQuery({
    queryKey: ['documents'],
    queryFn: () => api.get('/api/v1/documents').then((r) => r.data),
    refetchInterval: (query) => query.state.data?.some((item) => ['queued', 'processing'].includes(item.status)) ? 2000 : false,
  })
  const cases = useQuery({ queryKey: ['cases'], queryFn: () => api.get('/api/v1/cases').then((r) => r.data) })
  const upload = useMutation({
    mutationFn: async (file) => {
      if (!caseId) throw new Error('Select a DME case before uploading')
      const form = new FormData()
      form.append('file', file)
      return api.post(`/api/v1/documents/upload?case_id=${encodeURIComponent(caseId)}`, form, { headers: { 'Content-Type': 'multipart/form-data' } })
    },
    onSuccess: () => { toast.success('Document uploaded'); queryClient.invalidateQueries({ queryKey: ['documents'] }) },
    onError: (error) => toast.error(error.response?.data?.detail || error.message || 'Upload failed'),
  })
  const reprocess = useMutation({
    mutationFn: (id) => api.post(`/api/v1/documents/${id}/reprocess`),
    onSuccess: () => toast.success('Reprocessing job queued'),
  })
  const extract = useMutation({
    mutationFn: (id) => api.post(`/api/v1/extraction/${id}/run`),
    onSuccess: (response) => { toast.success('Document processing completed'); queryClient.invalidateQueries({ queryKey: ['documents'] }); return response.data },
    onError: (error) => toast.error(error.response?.data?.detail || 'Extraction failed'),
  })
  const onDrop = useCallback((accepted) => accepted.forEach((file) => upload.mutate(file)), [upload])
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    multiple: true,
    accept: { 'application/pdf': ['.pdf'], 'image/png': ['.png'], 'image/jpeg': ['.jpg', '.jpeg'], 'image/tiff': ['.tiff'], 'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'], 'text/plain': ['.txt'] },
  })
  if (documents.isLoading) return <LoadingState label="Loading documents..." />
  if (documents.isError) return <ErrorState error={documents.error} retry={documents.refetch} />
  return (
    <>
      <PageHeader title="Documents" description="Secure upload, processing status and organization-scoped document inventory." />
      <Card className="upload-card">
        <div className="upload-options"><label>Related DME case<select value={caseId} onChange={(event) => setCaseId(event.target.value)}><option value="">Select case</option>{(cases.data || []).map((item) => <option key={item.id} value={item.id}>{item.case_number}</option>)}</select></label></div>
        <div {...getRootProps()} className={`dropzone ${isDragActive ? 'active' : ''}`}><input {...getInputProps()} /><span className="dropzone-icon"><UploadCloud size={24} /></span><strong>{isDragActive ? 'Drop files now' : 'Drag documents here or browse'}</strong><p>PDF, PNG, JPG, TIFF, DOCX or TXT — maximum 25 MB</p></div>
      </Card>
      <Card className="table-card">
        {(documents.data || []).length ? (
          <div className="table-scroll"><table className="data-table"><thead><tr><th>Document</th><th>Type</th><th>Status</th><th>Size</th><th>SHA-256</th><th>Actions</th></tr></thead>
            <tbody>{documents.data.map((item) => <tr key={item.id}><td><strong>{item.filename}</strong><small className="table-subtext">{item.id}</small></td><td>{item.classification?.document_type || 'Pending classification'}</td><td><StatusBadge status={item.status} /></td><td>{Math.max(1, Math.round(item.size_bytes / 1024))} KB</td><td><code>{item.sha256?.slice(0, 12)}…</code></td><td><div className="table-actions"><Button size="sm" variant="secondary" icon={<RefreshCw size={14} />} onClick={() => reprocess.mutate(item.id)}>Reprocess</Button><Button size="sm" icon={<Download size={14} />} onClick={async () => { try { const r = await api.get(`/api/v1/documents/${item.id}/download`, { responseType: 'blob' }); const url = URL.createObjectURL(r.data); window.open(url, '_blank'); } catch (error) { toast.error(error.response?.data?.detail || 'Download unavailable') } }}>Download</Button><Button size="sm" onClick={() => extract.mutate(item.id)} loading={extract.isPending}>Extract</Button></div></td></tr>)}</tbody></table></div>
        ) : <EmptyState title="No documents uploaded" description="Select a case and upload one or more supported files." />}
      </Card>
    </>
  )
}
