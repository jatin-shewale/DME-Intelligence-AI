import { AlertCircle, LoaderCircle } from 'lucide-react'
import { motion } from 'framer-motion'
import { cn } from '../utils/cn'


export function Button({ children, variant = 'primary', size = 'md', loading, className, icon, ...props }) {
  return (
    <button className={cn('btn', `btn-${variant}`, `btn-${size}`, className)} disabled={loading || props.disabled} {...props}>
      {loading ? <LoaderCircle className="spin" size={17} /> : icon}
      {children}
    </button>
  )
}

export function Card({ children, className, animate = false }) {
  const Component = animate ? motion.div : 'div'
  const props = animate ? { initial: { opacity: 0, y: 10 }, animate: { opacity: 1, y: 0 } } : {}
  return <Component className={cn('card', className)} {...props}>{children}</Component>
}

export function Badge({ children, tone = 'neutral' }) {
  return <span className={cn('badge', `badge-${tone}`)}>{children}</span>
}

export function StatusBadge({ status }) {
  const value = String(status || 'unknown').toLowerCase()
  const tone = ['approved', 'published', 'verified', 'processed', 'completed', 'ok'].includes(value)
    ? 'success'
    : ['needs_review', 'needs_information', 'pending', 'processing', 'queued'].includes(value)
      ? 'warning'
      : ['rejected', 'failed', 'withdrawn'].includes(value)
        ? 'danger'
        : 'neutral'
  return <Badge tone={tone}>{status || 'Unknown'}</Badge>
}

export function PageHeader({ title, description, actions }) {
  return (
    <header className="page-header">
      <div>
        <h1>{title}</h1>
        {description && <p>{description}</p>}
      </div>
      {actions && <div className="page-actions">{actions}</div>}
    </header>
  )
}

export function EmptyState({ title, description, action }) {
  return (
    <div className="empty-state">
      <div className="empty-icon"><AlertCircle size={22} /></div>
      <h3>{title}</h3>
      <p>{description}</p>
      {action}
    </div>
  )
}

export function LoadingState({ label = 'Loading...' }) {
  return (
    <div className="loading-state">
      <LoaderCircle className="spin" size={22} />
      <span>{label}</span>
    </div>
  )
}

export function ErrorState({ error, retry }) {
  return (
    <div className="error-state">
      <AlertCircle size={20} />
      <div>
        <strong>Unable to load data</strong>
        <p>{error?.response?.data?.detail || error?.message || 'An unexpected error occurred.'}</p>
      </div>
      {retry && <Button variant="secondary" onClick={retry}>Retry</Button>}
    </div>
  )
}

export function StatCard({ label, value, icon: Icon, trend, tone = 'blue' }) {
  return (
    <Card className="stat-card" animate>
      <div className={cn('stat-icon', `stat-${tone}`)}>{Icon && <Icon size={20} />}</div>
      <div className="stat-copy">
        <span>{label}</span>
        <strong>{value}</strong>
        {trend && <small>{trend}</small>}
      </div>
    </Card>
  )
}
