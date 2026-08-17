import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import {
  FileText, Users, Building2, BookOpen, Layers, GitFork, Database, Sparkles,
  Search, Gauge, Target, ArrowUpRight, TrendingUp, Clock, Network,
} from 'lucide-react'
import { get } from '@/lib/api'
import type { DashboardOverview } from '@/lib/types'
import { Card, CardHeader, StatCard, Badge, SkeletonRows, Avatar, PageHeader } from '@/components/ui'
import { AreaTrend, Bars, Donut } from '@/components/charts'

export default function Dashboard() {
  const { data: overview, isLoading: loadingOverview } = useQuery({
    queryKey: ['dashboard', 'overview'],
    queryFn: () => get<DashboardOverview>('/dashboard/overview'),
  })
  const { data: charts, isLoading: loadingCharts } = useQuery({
    queryKey: ['dashboard', 'charts'],
    queryFn: () => get<any>('/dashboard/charts'),
  })

  return (
    <div>
      <PageHeader
        title={
          <>
            Research Intelligence <span className="gradient-text">Dashboard</span>
          </>
        }
        subtitle="Live view of your indexed corpus, retrieval health and research landscape"
        actions={
          <div className="flex items-center gap-2">
            <Badge tone="good"><span className="h-1.5 w-1.5 rounded-full bg-good" /> Corpus indexed</Badge>
            <Link to="/assistant">
              <span className="gradient-bg inline-flex items-center gap-1.5 rounded-lg px-3 py-2 text-xs font-semibold text-white shadow-glow transition hover:opacity-90">
                <Sparkles size={14} /> Ask the Assistant
              </span>
            </Link>
          </div>
        }
      />

      {/* ------------------------------ Stat cards ------------------------------ */}
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4 xl:grid-cols-8">
        {[
          { label: 'Indexed Papers', value: overview?.papers, icon: <FileText size={18} />, accent: '#6366f1' },
          { label: 'Authors', value: overview?.authors, icon: <Users size={18} />, accent: '#22d3ee' },
          { label: 'Institutions', value: overview?.institutions, icon: <Building2 size={18} />, accent: '#a78bfa' },
          { label: 'Journals', value: overview?.journals, icon: <BookOpen size={18} />, accent: '#f472b6' },
          { label: 'Research Topics', value: overview?.topics, icon: <Layers size={18} />, accent: '#fb923c' },
          { label: 'Citation Links', value: overview?.citations, icon: <GitFork size={18} />, accent: '#4ade80' },
          { label: 'Embeddings', value: overview?.embeddings, icon: <Database size={18} />, accent: '#38bdf8' },
          { label: 'AI Requests', value: overview?.ai_requests, icon: <Sparkles size={18} />, accent: '#f472b6' },
        ].map((s) => (
          <StatCard key={s.label} {...s} sub={s.label === 'Embeddings' ? <Badge tone="info">{overview?.vector_dim}d</Badge> : undefined} />
        ))}
      </div>

      <div className="mt-3 grid grid-cols-2 gap-3 md:grid-cols-4">
        <StatCard label="Search Requests" value={overview?.search_requests} icon={<Search size={18} />} accent="#facc15" />
        <StatCard label="Avg Retrieval Time" value={overview ? `${overview.avg_retrieval_ms}ms` : '—'} icon={<Clock size={18} />} accent="#2dd4bf" />
        <StatCard label="Semantic Accuracy" value={overview ? `${(overview.semantic_accuracy * 100).toFixed(1)}%` : '—'} icon={<Target size={18} />} accent="#c084fc" />
        <StatCard label="Vector DB Size" value={overview ? `${overview.vector_size_mb}MB` : '—'} icon={<Database size={18} />} accent="#60a5fa" sub={<Badge tone="neutral">{overview?.embedding_backend}</Badge>} />
      </div>

      {/* -------------------------------- Charts -------------------------------- */}
      <div className="mt-6 grid gap-4 lg:grid-cols-2">
        <Card className="p-5">
          <CardHeader title="Research Growth" subtitle="Papers indexed per year" />
          {loadingCharts ? <SkeletonRows rows={3} /> : <AreaTrend data={charts.research_growth} xKey="year" series={[{ key: 'count', name: 'Papers', color: '#6366f1' }]} height={240} />}
        </Card>
        <Card className="p-5">
          <CardHeader title="Citation Growth" subtitle="Total citations accumulated per year" />
          {loadingCharts ? <SkeletonRows rows={3} /> : <AreaTrend data={charts.citation_growth} xKey="year" series={[{ key: 'count', name: 'Citations', color: '#22d3ee' }]} height={240} />}
        </Card>
        <Card className="p-5">
          <CardHeader title="Topic Distribution" subtitle="Papers per research topic" />
          {loadingCharts ? <SkeletonRows rows={3} /> : <Donut data={charts.topic_distribution} height={250} />}
        </Card>
        <Card className="p-5">
          <CardHeader title="Institution Rankings" subtitle="Top institutions by paper output" />
          {loadingCharts ? <SkeletonRows rows={3} /> : <Bars data={charts.institution_rankings} xKey="name" yKey="value" color="#a78bfa" horizontal height={250} />}
        </Card>
        <Card className="p-5">
          <CardHeader title="Author Rankings" subtitle="Most-cited authors in the corpus" />
          {loadingCharts ? <SkeletonRows rows={3} /> : <Bars data={charts.author_rankings} xKey="name" yKey="value" color="#22d3ee" horizontal height={250} />}
        </Card>
        <Card className="p-5">
          <CardHeader title="Journal Impact" subtitle="Average citations per journal" />
          {loadingCharts ? <SkeletonRows rows={3} /> : <Bars data={charts.journal_impact} xKey="name" yKey="value" color="#f472b6" horizontal height={250} />}
        </Card>
      </div>

      {/* --------------------------- Bottom row --------------------------------- */}
      <div className="mt-4 grid gap-4 lg:grid-cols-3">
        <Card className="p-5 lg:col-span-2">
          <CardHeader
            title="Recently Indexed Papers"
            subtitle="Latest additions to the repository"
            action={<Link to="/papers" className="flex items-center gap-1 text-xs font-medium text-accent hover:underline">View all <ArrowUpRight size={13} /></Link>}
          />
          {loadingOverview ? (
            <SkeletonRows rows={4} />
          ) : (
            <div className="space-y-3">
              {overview!.recent_papers.map((p) => (
                <Link key={p.id} to={`/papers?id=${p.id}`} className="flex items-start gap-3 rounded-xl border border-line/5 bg-line/[0.03] p-3 transition hover:border-accent/30 hover:bg-line/5">
                  <div className="flex min-w-0 flex-1">
                    <div className="min-w-0 flex-1">
                      <div className="truncate text-sm font-medium text-ink">{p.title}</div>
                      <div className="mt-1 flex items-center gap-2 text-[11px] text-faint">
                        <span>{p.year}</span>·<span>{p.authors[0]?.name || 'Unknown'}{p.authors.length > 1 ? ' et al.' : ''}</span>·<Badge tone="neutral">{p.topic || 'General'}</Badge>
                      </div>
                    </div>
                    <div className="ml-3 shrink-0 text-right">
                      <div className="flex items-center gap-1 font-mono text-xs text-accent"><GitFork size={11} /> {p.citation_count}</div>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </Card>
        <Card className="p-5">
          <CardHeader title="Platform Health" />
          <div className="space-y-3 text-sm">
            <HealthRow icon={<Gauge size={15} />} label="Vector backend" value={overview?.embedding_backend || '—'} />
            <HealthRow icon={<Network size={15} />} label="Knowledge graph nodes" value={overview?.kg_nodes?.toLocaleString() || '—'} />
            <HealthRow icon={<Database size={15} />} label="Embedding dimension" value={overview?.vector_dim ? `${overview.vector_dim}` : '—'} />
            <HealthRow icon={<Users size={15} />} label="Registered users" value={overview?.users?.toLocaleString() || '—'} />
            <HealthRow icon={<Clock size={15} />} label="p95 retrieval" value={overview ? `${overview.avg_retrieval_ms}ms` : '—'} />
          </div>
          <div className="mt-5 rounded-xl bg-gradient-to-br from-accent/10 to-accent2/10 p-4">
            <div className="flex items-center gap-2 text-xs font-semibold text-accent"><TrendingUp size={14} /> Emerging signal</div>
            <p className="mt-1.5 text-[11px] leading-relaxed text-muted">
              The corpus shows the strongest recent growth in transformer architectures,
              retrieval-augmented generation and federated learning — explore the
              <Link to="/trends" className="text-accent"> trends module </Link> for forecasts.
            </p>
          </div>
        </Card>
      </div>
    </div>
  )
}

function HealthRow({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <div className="flex items-center justify-between rounded-lg bg-line/5 px-3 py-2.5">
      <span className="flex items-center gap-2 text-muted"><span className="text-faint">{icon}</span>{label}</span>
      <span className="font-mono text-xs text-ink">{value}</span>
    </div>
  )
}
