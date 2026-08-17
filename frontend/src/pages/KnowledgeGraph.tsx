import { useMemo, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Network, Search } from 'lucide-react'
import { get } from '@/lib/api'
import type { GraphNode, GraphEdge } from '@/lib/types'
import { PageHeader, Card, CardHeader, Button, Input, Badge, Select } from '@/components/ui'
import { CytoscapeGraph, nodeLegend } from '@/components/graphs'

export default function KnowledgeGraph() {
  const [paperId, setPaperId] = useState<number | null>(null)
  const [topicId, setTopicId] = useState<number | null>(null)
  const [limit, setLimit] = useState(80)
  const [layout, setLayout] = useState('cose')
  const [selected, setSelected] = useState<GraphNode | null>(null)

  const { data: options } = useQuery({ queryKey: ['search-options'], queryFn: () => get<any>('/search/options') })
  const { data, isLoading } = useQuery({
    queryKey: ['kg', paperId, topicId, limit],
    queryFn: () => get<any>(`/graph/knowledge?paper_id=${paperId || ''}&topic_id=${topicId || ''}&limit=${limit}`),
    enabled: !!(paperId || topicId),
  })

  const nodes = useMemo(() => data?.nodes || [], [data])
  const edges = useMemo(() => data?.edges || [], [data])
  const legend = nodeLegend()

  return (
    <div>
      <PageHeader
        title="Knowledge Graph"
        subtitle="AI-extracted entities and relations — authors, methods, datasets, topics and institutions"
      />

      <Card className="mb-4 p-4">
        <div className="flex flex-wrap items-end gap-3">
          <div>
            <div className="mb-1.5 text-xs text-faint">Focus by paper</div>
            <div className="flex gap-2">
              <Input type="number" placeholder="Paper ID" value={paperId ?? ''} onChange={(e) => setPaperId(e.target.value ? Number(e.target.value) : null)} className="w-32" />
            </div>
          </div>
          <div>
            <div className="mb-1.5 text-xs text-faint">Focus by topic</div>
            <Select value={topicId ?? ''} onChange={(e) => setTopicId(e.target.value ? Number(e.target.value) : null)} className="w-52">
              <option value="">All topics</option>
              {options?.topics?.map((t: any) => <option key={t.id} value={t.id}>{t.name}</option>)}
            </Select>
          </div>
          <Select value={String(limit)} onChange={(e) => setLimit(Number(e.target.value))} className="w-32">
            <option value="40">40 papers</option>
            <option value="80">80 papers</option>
            <option value="120">120 papers</option>
          </Select>
          <Select value={layout} onChange={(e) => setLayout(e.target.value)} className="w-32">
            <option value="cose">Cose</option>
            <option value="concentric">Concentric</option>
            <option value="breadthfirst">Layers</option>
          </Select>
        </div>
      </Card>

      <div className="grid gap-4 xl:grid-cols-[1fr_300px]">
        <Card className="overflow-hidden">
          {isLoading ? (
            <div className="p-6 text-sm text-faint">Building knowledge graph…</div>
          ) : data ? (
            <CytoscapeGraph nodes={nodes} edges={edges} height={620} layout={layout} onNodeClick={setSelected} />
          ) : (
            <div className="flex h-[620px] items-center justify-center text-sm text-faint">
              <div className="text-center">
                <Network size={32} className="mx-auto text-faint/60" />
                <p className="mt-3">Choose a paper or topic to materialize its knowledge graph.</p>
              </div>
            </div>
          )}
        </Card>

        <div className="space-y-4">
          <Card className="p-4">
            <CardHeader title="Node types" subtitle={`${data?.stats?.nodes || 0} nodes · ${data?.stats?.edges || 0} relations`} />
            <div className="space-y-1.5">
              {legend.map((l) => (
                <div key={l.type} className="flex items-center gap-2 text-xs">
                  <span className="h-3 w-3 rounded-full" style={{ background: l.color }} />
                  <span className="capitalize text-muted">{l.type}</span>
                </div>
              ))}
            </div>
            <div className="mt-3 text-[11px] leading-relaxed text-faint">
              Relations: authored_by · affiliated_with · based_on · uses · evaluated_on · extends · compared_with
            </div>
          </Card>
          {selected && (
            <Card className="p-4">
              <CardHeader title="Selected node" />
              <div className="space-y-2 text-xs">
                <div><span className="text-faint">Type</span> <Badge tone="accent" className="ml-2">{selected.type}</Badge></div>
                <div><span className="text-faint">Label</span> <div className="mt-0.5 text-sm text-ink">{selected.label}</div></div>
                {selected.citations !== undefined && <div><span className="text-faint">Citations</span> <span className="ml-2 font-mono text-ink">{selected.citations}</span></div>}
                {selected.year && <div><span className="text-faint">Year</span> <span className="ml-2 font-mono text-ink">{selected.year}</span></div>}
                {selected.type === 'paper' && (
                  <Button size="sm" variant="secondary" className="mt-2" onClick={() => { setPaperId(Number(selected.id)); setSelected(null) }} icon={<Search size={12} />}>Focus graph on this paper</Button>
                )}
              </div>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}
