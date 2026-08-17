import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { BookOpen, Search } from 'lucide-react'
import { get } from '@/lib/api'
import type { Paginated } from '@/lib/types'
import { PageHeader, Card, CardHeader, Input, Badge, Table, TRow, TCell, SkeletonRows, Pagination, Dialog } from '@/components/ui'
import { AreaTrend, Bars } from '@/components/charts'

export default function Journals() {
  const [page, setPage] = useState(1)
  const [q, setQ] = useState('')
  const [selectedId, setSelectedId] = useState<number | null>(null)

  const { data, isLoading } = useQuery({
    queryKey: ['journals', page, q],
    queryFn: () => get<Paginated<any>>('/journals', { page, page_size: 20, q: q || undefined }),
  })
  const { data: profile } = useQuery({
    queryKey: ['journal', selectedId],
    queryFn: () => get<any>(`/journals/${selectedId}`),
    enabled: !!selectedId,
  })

  return (
    <div>
      <PageHeader title="Journal Analytics" subtitle="300+ journals — impact, volume and topic mix" />
      <div className="mb-4 w-72">
        <div className="relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-faint" />
          <Input value={q} onChange={(e) => { setQ(e.target.value); setPage(1) }} placeholder="Search journals…" className="pl-9" />
        </div>
      </div>

      <Card className="overflow-hidden">
        {isLoading ? (
          <div className="p-4"><SkeletonRows rows={8} /></div>
        ) : (
          <Table headers={['Journal', 'Publisher', 'Field', 'Papers', 'Avg Citations', 'Impact Factor']}>
            {data?.items.map((j) => (
              <TRow key={j.id} onClick={() => setSelectedId(j.id)}>
                <TCell>
                  <div className="flex items-center gap-2.5">
                    <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-accent/15 text-accent"><BookOpen size={15} /></span>
                    <span className="max-w-[300px] truncate font-medium text-ink">{j.name}</span>
                  </div>
                </TCell>
                <TCell className="text-muted">{j.publisher}</TCell>
                <TCell><Badge tone="neutral">{j.field}</Badge></TCell>
                <TCell className="font-mono">{j.paper_count}</TCell>
                <TCell className="font-mono text-accent">{j.avg_citations}</TCell>
                <TCell><Badge tone="good">{j.impact_factor}</Badge></TCell>
              </TRow>
            ))}
          </Table>
        )}
        {data && <div className="px-4 pb-3"><Pagination page={data.page} pages={data.pages} onPage={setPage} total={data.total} /></div>}
      </Card>

      <Dialog open={!!selectedId} onClose={() => setSelectedId(null)} title={profile?.journal?.name} wide>
        {profile ? (
          <div className="space-y-5">
            <div className="flex flex-wrap gap-2">
              <Badge tone="accent">{profile.paper_count} papers</Badge>
              <Badge tone="info">{profile.total_citations} total cites</Badge>
              <Badge tone="good">{profile.avg_citations} avg cites</Badge>
              <Badge tone="neutral">{profile.journal.publisher} · IF {profile.journal.impact_factor}</Badge>
            </div>
            <div className="grid gap-4 lg:grid-cols-2">
              <Card className="p-4">
                <CardHeader title="Publication timeline" />
                <AreaTrend data={profile.timeline} xKey="year" series={[{ key: 'count', name: 'Papers', color: '#f472b6' }]} height={220} />
              </Card>
              <Card className="p-4">
                <CardHeader title="Topic mix" />
                <Bars data={profile.topics.map((t: any) => ({ name: t.name.slice(0, 22), value: t.papers }))} xKey="name" yKey="value" color="#a78bfa" horizontal height={220} />
              </Card>
            </div>
            <Card className="p-4">
              <CardHeader title="Most-cited papers" />
              <div className="space-y-2">
                {profile.top_papers.map((p: any) => (
                  <div key={p.id} className="rounded-xl bg-line/5 p-3">
                    <div className="text-xs font-medium text-ink">{p.title}</div>
                    <div className="mt-1 text-[10px] text-faint">{p.authors[0]?.name} · {p.year} · {p.citation_count} cites</div>
                  </div>
                ))}
              </div>
            </Card>
          </div>
        ) : (
          <SkeletonRows rows={5} />
        )}
      </Dialog>
    </div>
  )
}
