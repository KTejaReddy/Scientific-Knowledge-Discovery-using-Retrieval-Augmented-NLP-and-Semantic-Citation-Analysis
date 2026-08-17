import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Users, Search, Award, BookOpen, GitFork } from 'lucide-react'
import { get } from '@/lib/api'
import type { Paginated, Author } from '@/lib/types'
import { PageHeader, Card, CardHeader, Input, Button, Badge, Table, TRow, TCell, SkeletonRows, Pagination, Dialog, Avatar, EmptyState } from '@/components/ui'
import { AreaTrend } from '@/components/charts'
import { CytoscapeGraph } from '@/components/graphs'

export default function Authors() {
  const [page, setPage] = useState(1)
  const [q, setQ] = useState('')
  const [selectedId, setSelectedId] = useState<number | null>(null)

  const { data, isLoading } = useQuery({
    queryKey: ['authors', page, q],
    queryFn: () => get<Paginated<Author>>('/authors', { page, page_size: 20, q: q || undefined }),
  })
  const { data: profile } = useQuery({
    queryKey: ['author', selectedId],
    queryFn: () => get<any>(`/authors/${selectedId}`),
    enabled: !!selectedId,
  })

  return (
    <div>
      <PageHeader
        title="Author Analytics"
        subtitle="H-index, citation counts, co-authorship networks and research areas"
      />
      <div className="mb-4 flex items-center gap-2">
        <div className="relative w-72">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-faint" />
          <Input value={q} onChange={(e) => { setQ(e.target.value); setPage(1) }} placeholder="Search authors…" className="pl-9" />
        </div>
      </div>

      <Card className="overflow-hidden">
        {isLoading ? (
          <div className="p-4"><SkeletonRows rows={8} /></div>
        ) : (
          <Table headers={['Author', 'Affiliation', 'Areas', 'Publications', 'H-index', 'Citations']}>
            {data?.items.map((a) => (
              <TRow key={a.id} onClick={() => setSelectedId(a.id)}>
                <TCell>
                  <div className="flex items-center gap-2.5">
                    <Avatar name={a.name} size={30} />
                    <span className="font-medium text-ink">{a.name}</span>
                  </div>
                </TCell>
                <TCell className="max-w-[220px] truncate text-muted">{a.affiliation || '—'}</TCell>
                <TCell className="max-w-[180px]">
                  <div className="flex flex-wrap gap-1">
                    {(a.research_areas || []).slice(0, 2).map((r) => <Badge key={r} tone="neutral">{r}</Badge>)}
                  </div>
                </TCell>
                <TCell className="font-mono">{a.publication_count}</TCell>
                <TCell><Badge tone="accent">{a.h_index}</Badge></TCell>
                <TCell className="font-mono text-accent">{a.citation_count}</TCell>
              </TRow>
            ))}
          </Table>
        )}
        {data && <div className="px-4 pb-3"><Pagination page={data.page} pages={data.pages} onPage={setPage} total={data.total} /></div>}
      </Card>

      <Dialog open={!!selectedId} onClose={() => setSelectedId(null)} title={profile?.author?.name || 'Author profile'} wide>
        {profile ? (
          <div className="space-y-5">
            <div className="flex flex-wrap items-center gap-3">
              <Avatar name={profile.author.name} size={48} />
              <div>
                <div className="text-lg font-bold text-ink">{profile.author.name}</div>
                <div className="text-xs text-faint">{profile.author.affiliation} · ORCID {profile.author.orcid || '—'}</div>
              </div>
              <div className="ml-auto flex gap-2">
                <Badge tone="accent"><Award size={10} /> h-index {profile.h_index}</Badge>
                <Badge tone="info"><BookOpen size={10} /> {profile.publication_count} papers</Badge>
                <Badge tone="good"><GitFork size={10} /> {profile.citation_count} cites</Badge>
              </div>
            </div>

            <div className="grid gap-4 lg:grid-cols-2">
              <Card className="p-4">
                <CardHeader title="Publication timeline" />
                <AreaTrend data={profile.timeline} xKey="year" series={[{ key: 'count', name: 'Papers', color: '#6366f1' }]} height={200} />
              </Card>
              <Card className="p-4">
                <CardHeader title="Co-authors" subtitle="Top collaborators by shared papers" />
                <div className="max-h-44 space-y-1.5 overflow-y-auto">
                  {profile.coauthors.map((c: any) => (
                    <div key={c.id} className="flex items-center justify-between rounded-lg bg-line/5 px-3 py-2 text-xs">
                      <span className="text-ink">{c.name}</span>
                      <span className="font-mono text-faint">{c.papers} papers</span>
                    </div>
                  ))}
                  {!profile.coauthors.length && <p className="text-xs text-faint">No co-authors found.</p>}
                </div>
              </Card>
            </div>

            <Card className="p-4">
              <CardHeader title="Collaboration network" subtitle="Co-authorship graph" />
              <CytoscapeGraph nodes={profile.collaboration_graph.nodes} edges={profile.collaboration_graph.edges} height={280} layout="cose" />
            </Card>

            <div>
              <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-faint">Research areas</div>
              <div className="flex flex-wrap gap-1.5">
                {profile.research_areas.map((r: string) => <Badge key={r} tone="info">{r}</Badge>)}
              </div>
            </div>
          </div>
        ) : (
          <SkeletonRows rows={6} />
        )}
      </Dialog>
    </div>
  )
}
