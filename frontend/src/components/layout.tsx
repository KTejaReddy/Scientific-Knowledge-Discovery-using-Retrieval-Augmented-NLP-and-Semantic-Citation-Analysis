import { useMemo, useState } from 'react'
import { NavLink, useLocation, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  LayoutDashboard, Library, FileText, Search, Sparkles, MessageSquareText, GitFork,
  Network, TrendingUp, Layers, Users, Building2, BookOpen, Lightbulb, Scale,
  Newspaper, CalendarRange, Bookmark, FolderOpen, Highlighter, Plug, ShieldCheck,
  Settings, UserCog, Database, NotebookPen, LogOut, Search as SearchIcon, Bell,
} from 'lucide-react'
import { useAuth } from '@/lib/auth'
import { Avatar, Badge } from '@/components/ui'

const NAV = [
  { section: 'Workspace', items: [
    { to: '/', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/library', label: 'Research Library', icon: Library },
    { to: '/workspace', label: 'AI Workspace', icon: NotebookPen },
  ]},
  { section: 'Research', items: [
    { to: '/papers', label: 'Paper Repository', icon: FileText },
    { to: '/search', label: 'Semantic Search', icon: Search },
    { to: '/assistant', label: 'AI Research Assistant', icon: Sparkles },
    { to: '/rag', label: 'RAG Workspace', icon: MessageSquareText },
  ]},
  { section: 'Intelligence', items: [
    { to: '/citation', label: 'Citation Explorer', icon: GitFork },
    { to: '/knowledge-graph', label: 'Knowledge Graph', icon: Network },
    { to: '/trends', label: 'Research Trends', icon: TrendingUp },
    { to: '/topics', label: 'Topic Modeling', icon: Layers },
    { to: '/gaps', label: 'Research Gap Analysis', icon: Lightbulb },
    { to: '/compare', label: 'Paper Comparison', icon: Scale },
    { to: '/reviews', label: 'AI Literature Review', icon: Newspaper },
    { to: '/timeline', label: 'Research Timeline', icon: CalendarRange },
  ]},
  { section: 'Analytics', items: [
    { to: '/authors', label: 'Author Analytics', icon: Users },
    { to: '/institutions', label: 'Institution Analytics', icon: Building2 },
    { to: '/journals', label: 'Journal Analytics', icon: BookOpen },
    { to: '/vector', label: 'Vector Explorer', icon: Database },
  ]},
  { section: 'System', items: [
    { to: '/bookmarks', label: 'Bookmarks', icon: Bookmark },
    { to: '/collections', label: 'Collections', icon: FolderOpen },
    { to: '/annotations', label: 'Annotations', icon: Highlighter },
    { to: '/integrations', label: 'Integrations', icon: Plug },
    { to: '/audit', label: 'Audit Logs', icon: ShieldCheck },
    { to: '/settings', label: 'Settings', icon: Settings },
    ...(true ? [{ to: '/admin', label: 'Admin · Users', icon: UserCog }] : []),
  ]},
]

export function AppShell({ children }: { children: React.ReactNode }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [collapsed, setCollapsed] = useState(false)
  const [globalQuery, setGlobalQuery] = useState('')

  const isAdmin = user?.role === 'admin'
  const nav = useMemo(() => NAV.map((s) => ({ ...s, items: s.items.filter((i) => i.to !== '/admin' || isAdmin) })), [isAdmin])

  const submitGlobal = (e: React.FormEvent) => {
    e.preventDefault()
    if (globalQuery.trim()) navigate(`/search?q=${encodeURIComponent(globalQuery.trim())}`)
  }

  return (
    <div className="flex h-full">
      {/* ------------------------------ Sidebar ------------------------------ */}
      <aside
        className={cn('glass sticky top-0 z-30 flex h-screen shrink-0 flex-col transition-all duration-300', collapsed ? 'w-[76px]' : 'w-[248px]')}
      >
        <div className="flex h-16 items-center gap-3 border-b border-line/10 px-5">
          <div className="gradient-bg flex h-9 w-9 shrink-0 items-center justify-center rounded-xl text-lg font-black text-white shadow-glow">S</div>
          {!collapsed && (
            <div className="min-w-0">
              <div className="text-sm font-bold tracking-tight text-ink">SciLens</div>
              <div className="text-[10px] font-medium uppercase tracking-widest text-faint">Research Intelligence</div>
            </div>
          )}
        </div>
        <nav className="flex-1 space-y-5 overflow-y-auto px-3 py-4">
          {nav.map((section) => (
            <div key={section.section}>
              {!collapsed && (
                <div className="mb-1.5 px-3 text-[10px] font-semibold uppercase tracking-[0.14em] text-faint">{section.section}</div>
              )}
              <div className="space-y-0.5">
                {section.items.map((item) => (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.to === '/'}
                    title={item.label}
                    className={({ isActive }) =>
                      cn(
                        'group relative flex items-center gap-3 rounded-lg px-3 py-2 text-[13px] font-medium transition-all',
                        collapsed && 'justify-center px-0',
                        isActive ? 'text-accent' : 'text-muted hover:bg-line/10 hover:text-ink',
                      )
                    }
                  >
                    {({ isActive }) => (
                      <>
                        {isActive && <motion.span layoutId="nav-pill" className="absolute inset-0 rounded-lg bg-accent/12 shadow-glow" transition={{ type: 'spring', stiffness: 400, damping: 32 }} />}
                        <item.icon size={17} className="relative z-10 shrink-0" />
                        {!collapsed && <span className="relative z-10">{item.label}</span>}
                      </>
                    )}
                  </NavLink>
                ))}
              </div>
            </div>
          ))}
        </nav>
        <div className="border-t border-line/10 p-3">
          {!collapsed ? (
            <div className="flex items-center gap-3 rounded-xl bg-line/5 p-2.5">
              <Avatar name={user?.full_name || 'User'} size={32} />
              <div className="min-w-0 flex-1">
                <div className="truncate text-xs font-semibold text-ink">{user?.full_name}</div>
                <Badge tone={user?.role === 'admin' ? 'accent' : 'neutral'} className="mt-0.5">{user?.role_display}</Badge>
              </div>
              <button onClick={logout} className="text-faint transition hover:text-bad" title="Sign out">
                <LogOut size={15} />
              </button>
            </div>
          ) : (
            <button onClick={logout} className="flex w-full justify-center text-faint transition hover:text-bad" title="Sign out">
              <LogOut size={16} />
            </button>
          )}
        </div>
      </aside>

      {/* ------------------------------- Main -------------------------------- */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="glass sticky top-0 z-20 flex h-16 items-center gap-4 border-b border-line/10 px-6">
          <button
            onClick={() => setCollapsed((v) => !v)}
            className="text-faint transition hover:text-ink"
            title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M4 6h16M4 12h16M4 18h16" /></svg>
          </button>
          <form onSubmit={submitGlobal} className="relative hidden max-w-xl flex-1 md:block">
            <SearchIcon size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-faint" />
            <input
              value={globalQuery}
              onChange={(e) => setGlobalQuery(e.target.value)}
              placeholder="Semantic search across 10,000+ papers…"
              className="h-9.5 w-full rounded-full border border-line/15 bg-raised/50 pl-10 pr-4 text-sm text-ink placeholder:text-faint transition focus:border-accent/50 focus:outline-none focus:ring-2 focus:ring-accent/15"
            />
          </form>
          <div className="ml-auto flex items-center gap-2.5">
            <span className="hidden rounded-full border border-line/10 bg-raised/50 px-3 py-1 font-mono text-[11px] text-faint lg:block">
              {location.pathname}
            </span>
            <button className="relative text-faint transition hover:text-ink" title="Notifications">
              <Bell size={17} />
              <span className="absolute -right-0.5 -top-0.5 h-2 w-2 rounded-full bg-bad" />
            </button>
          </div>
        </header>
        <main className="flex-1 overflow-y-auto">
          <div className="mx-auto max-w-[1400px] px-6 py-6">{children}</div>
        </main>
      </div>
    </div>
  )
}

// tiny cn helper to avoid extra imports in this file
function cn(...args: (string | false | null | undefined)[]) {
  return args.filter(Boolean).join(' ')
}
