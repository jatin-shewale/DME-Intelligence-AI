import { useEffect, useState } from 'react'
import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import {
  Activity, BarChart3, Bell, ChevronLeft, ChevronRight, ClipboardCheck,
  FileText, FolderHeart, LayoutDashboard, Menu, Moon, PanelLeftClose,
  Search, Settings, ShieldCheck, Sun, Users, Stethoscope,
  Boxes, Scale, BrainCircuit, BookOpen, ScrollText, LogOut,
} from 'lucide-react'
import toast from 'react-hot-toast'
import api from '../services/api'
import { useAuthStore } from '../store/authStore'
import { useTheme } from '../hooks/useTheme'
import { cn } from '../utils/cn'

const navSections = [
  { label: 'Workspace', items: [
    { label: 'Overview', to: '/app', icon: LayoutDashboard },
    { label: 'Patients', to: '/app/patients', icon: Users },
    { label: 'Providers', to: '/app/providers', icon: Stethoscope },
    { label: 'DME Cases', to: '/app/cases', icon: FolderHeart },
    { label: 'Documents', to: '/app/documents', icon: FileText },
  ]},
  { label: 'Intelligence', items: [
    { label: 'AI Processing', to: '/app/ai-processing', icon: BrainCircuit },
    { label: 'Equipment & HCPCS', to: '/app/equipment', icon: Boxes },
    { label: 'Clinical Evidence', to: '/app/clinical-evidence', icon: Activity },
    { label: 'Payer Policies', to: '/app/policies', icon: BookOpen },
    { label: 'AI Workflows', to: '/app/workflows', icon: Scale },
  ]},
  { label: 'Operations', items: [
    { label: 'Review Queue', to: '/app/reviews', icon: ClipboardCheck },
    { label: 'Reports', to: '/app/reports', icon: ScrollText },
    { label: 'Analytics', to: '/app/analytics', icon: BarChart3 },
    { label: 'Audit Logs', to: '/app/audit', icon: ShieldCheck },
    { label: 'Settings', to: '/app/settings', icon: Settings },
  ]},
]

export default function DashboardLayout() {
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [search, setSearch] = useState('')
  const location = useLocation()
  const navigate = useNavigate()
  const { user, logout } = useAuthStore()
  const { theme, toggle } = useTheme()

  useEffect(() => {
    const expired = () => {
      logout()
      toast.error('Your session has expired. Please sign in again.')
      navigate('/login')
    }
    window.addEventListener('dme:session-expired', expired)
    return () => window.removeEventListener('dme:session-expired', expired)
  }, [logout, navigate])

  const handleSearch = (event) => {
    event.preventDefault()
  }

  const handleLogout = async () => {
    const refreshToken = localStorage.getItem('dme_refresh_token')
    if (refreshToken) {
      try {
        await api.post(`/api/v1/auth/logout?refresh_token=${encodeURIComponent(refreshToken)}`)
      } catch {
        // Local logout is still completed if the server is unavailable.
      }
    }
    logout()
    toast.success('Signed out')
    navigate('/login')
  }

  const title = navSections.flatMap((section) => section.items).find((item) => location.pathname === item.to)?.label
    || 'Workspace'

  return (
    <div className={cn('dashboard-shell', collapsed && 'sidebar-collapsed')}>
      {mobileOpen && <button className="drawer-backdrop" aria-label="Close navigation" onClick={() => setMobileOpen(false)} />}
      <aside className={cn('sidebar', mobileOpen && 'sidebar-open')}>
        <div className="brand-row">
          <NavLink to="/app" className="brand">
            <span className="brand-mark"><FolderHeart size={19} /></span>
            {!collapsed && <span>DME <b>Intelligence</b></span>}
          </NavLink>
          <button className="icon-button sidebar-close" onClick={() => setMobileOpen(false)} aria-label="Close sidebar">
            <ChevronLeft size={18} />
          </button>
        </div>

        <nav className="sidebar-nav" aria-label="Application navigation">
          {navSections.map((section) => (
            <div className="nav-section" key={section.label}>
              {!collapsed && <span className="nav-section-label">{section.label}</span>}
              {section.items.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === '/app'}
                  onClick={() => setMobileOpen(false)}
                  className={({ isActive }) => cn('nav-link', isActive && 'active')}
                  title={collapsed ? item.label : undefined}
                >
                  <item.icon size={18} />
                  {!collapsed && <span>{item.label}</span>}
                </NavLink>
              ))}
            </div>
          ))}
        </nav>

        <div className="sidebar-footer">
          <button className="collapse-button" onClick={() => setCollapsed((value) => !value)} aria-label="Collapse sidebar">
            {collapsed ? <ChevronRight size={17} /> : <PanelLeftClose size={17} />}
            {!collapsed && <span>Collapse</span>}
          </button>
          <button className="user-chip" onClick={() => navigate('/app/settings')}>
            <span className="avatar">{(user?.full_name || user?.email || 'A').charAt(0).toUpperCase()}</span>
            {!collapsed && (
              <span className="user-copy">
                <strong>{user?.full_name || 'Administrator'}</strong>
                <small>{user?.role || 'User'}</small>
              </span>
            )}
          </button>
        </div>
      </aside>

      <div className="dashboard-main">
        <header className="topbar">
          <button className="icon-button mobile-menu" onClick={() => setMobileOpen(true)} aria-label="Open navigation">
            <Menu size={20} />
          </button>
          <div className="breadcrumb">
            <span>Workspace</span>
            <ChevronRight size={14} />
            <strong>{title}</strong>
          </div>
          <form className="global-search" onSubmit={handleSearch}>
            <Search size={17} />
            <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search workspace" aria-label="Search workspace" />
            <kbd>⌘ K</kbd>
          </form>
          <div className="topbar-actions">
            <button className="icon-button" onClick={toggle} aria-label="Toggle theme">
              {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
            </button>
            <button className="icon-button notification-button" aria-label="Notifications">
              <Bell size={18} />
              <span />
            </button>
            <button className="icon-button" onClick={handleLogout} aria-label="Sign out" title="Sign out">
              <LogOut size={18} />
            </button>
          </div>
        </header>
        <main className="dashboard-content">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
