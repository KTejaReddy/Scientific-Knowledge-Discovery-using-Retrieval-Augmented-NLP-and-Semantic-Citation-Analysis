import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Building2, Search, Globe } from 'lucide-react'
import { get } from '@/lib/api'
import type { Paginated } from '@/lib/types'
import { PageHeader, Card, CardHeader, Input, Badge, Table, TRow, TCell, SkeletonRows, Pagination, Dialog, EmptyState } from '@/components/ui'
import { Bars, Donut } from '@/components/charts'

export default function Institutions() {
  const [page, setPage] = useState(1)
  const [q, setQ] = useState('')
  const [selectedId, setSelectedId] = useState<number | null>(null)

  const { data, isLoading } = useQuery({
    queryKey: ['institutions', page, q],
    queryFn: () => get<Paginated<any>>('/institutions', { page, page_size: 20, q: q || undefined }),
  })
  const { data: profile } = useQuery({
    queryKey: ['institution', selectedId],
    queryFn: () => get<any>(`/institutions/${selectedId}`),
    enabled: !!selectedId,
  })

  return (
    <div>
      <PageHeader title="Institution Analytics" subtitle="500+ institutions — output, impact and research focus" />
      <div className="mb-4 w-72">
        <div className="relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-faint" />
          <Input value={q} onChange={(e) => { setQ(e.target.value); setPage(1) }} placeholder="Search institutions…" className="pl-9" />
        </div>
      </div>

      <Card className="overflow-hidden">
        {isLoading ? (
          <div className="p-4"><SkeletonRows rows={8} /></div>
        ) : (
          <Table headers={['Institution', 'Country', 'Type', 'Authors', 'Papers']}>
            {data?.items.map((inst) => (
              <TRow key={inst.id} onClick={() => setSelectedId(inst.id)}>
                <TCell>
                  <div className="flex items-center gap-2.5">
                    <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-accent/15 text-accent"><Building2 size={15} /></span>
                    <span className="font-medium text-ink">{inst.name}</span>
                  </div>
                </TCell>
                <TCell><span className="flex items-center gap-1 text-muted"><Globe size={11} /> {inst.country}</span></TCell>
                <TCell><Badge tone="neutral">{inst.type}</Badge></TCell>
                <TCell className="font-mono">{inst.author_count}</TCell>
                <TCell><Badge tone="accent">{inst.paper_count}</Badge></TCell>
              </TRow>
            ))}
          </Table>
        )}
        {data && <div className="px-4 pb-3"><Pagination page={data.page} pages={data.pages} onPage={setPage} total={data.total} /></div>}
      </Card>

      <Dialog open={!!selectedId} onClose={() => setSelectedId(null)} title={profile?.institution?.name} wide>
        {profile ? (
          <div className="space-y-5">
            <div className="flex flex-wrap gap-2">
              <Badge tone="accent">{profile.paper_count} papers</Badge>
              <Badge tone="info">{profile.author_count} authors</Badge>
              <Badge tone="good">{profile.citation_count} citations</Badge>
              <Badge tone="neutral">{profile.institution.country} · est. {profile.institution.founded_year}</Badge>
            </div>
            <div className="grid gap-4 lg:grid-cols-2">
              <Card className="p-4">
                <CardHeader title="Top authors" />
                <div className="space-y-1.5">
                  {profile.top_authors.map((a: any) => (
                    <div key={a.name} className="flex items-center justify-between rounded-lg bg-line/5 px-3 py-2 text-xs">
                      <span className="text-ink">{a.name}</span>
                      <span className="font-mono text-faint">{a.papers} papers · {a.citations} cites</span>
                    </div>
                  ))}
                </div>
              </Card>
              <Card className="p-4">
                <CardHeader title="Topic focus" />
                <Donut data={profile.topics} height={220} />
              </Card>
            </div>
            <Card className="p-4">
              <CardHeader title="Preferred journals" />
              <div className="flex flex-wrap gap-1.5">
                {profile.top_journals.map((j: any) => <Badge key={j.name} tone="neutral">{j.name} · {j.papers}</Badge>)}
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
