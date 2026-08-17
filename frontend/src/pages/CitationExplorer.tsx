import { useMemo, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { GitFork, Search, Route, Users2, ArrowRight } from 'lucide-react'
import { get } from '@/lib/api'
import type { GraphNode, GraphEdge } from '@/lib/types'
import { PageHeader, Card, CardHeader, Button, Input, Badge, Select, SkeletonRows, Table, TRow, TCell } from '@/components/ui'
import { CytoscapeGraph } from '@/components/graphs'

export default function CitationExplorer() {
  const [paperId, setPaperId] = useState<number | null>(null)
  const [inputId, setInputId] = useState('')
  const [depth, setDepth] = useState(2)
  const [layout, setLayout] = useState('cose')
  const [pathA, setPathA] = useState('')
  const [pathB, setPathB] = useState('')

  const { data: graph, isLoading: graphLoading } = useQuery({
    queryKey: ['citation-ego', paperId, depth],
    queryFn: () => get<{ nodes: GraphNode[]; edges: GraphEdge[]; center: number }>(`/graph/citation/ego?paper_id=${paperId}&depth=${depth}&max_nodes=180`),
    enabled: !!paperId,
  })
  const { data: metrics } = useQuery({ queryKey: ['citation-metrics'], queryFn: () => get<any>('/graph/citation/metrics') })
  const { data: pagerank } = useQuery({ queryKey: ['pagerank'], queryFn: () => get<{ items: any[] }>('/graph/citation/pagerank?n=15') })
  const { data: communities } = useQuery({ queryKey: ['communities'], queryFn: () => get<{ items: any[] }>('/graph/citation/communities?n=8') })
  const { data: pathResult, refetch: runPath } = useQuery({
    queryKey: ['citation-path', pathA, pathB],
    queryFn: () => get<any>(`/graph/citation/path?a=${pathA}&b=${pathB}`),
    enabled: false,
  })

  const loadPaper = () => {
    const id = Number(inputId)
    if (id > 0) setPaperId(id)
  }

  const nodes = useMemo(() => graph?.nodes || [], [graph])
  const edges = useMemo(() => graph?.edges || [], [graph])

  return (
    <div>
      <PageHeader
        title="Citation Explorer"
        subtitle="Interactive citation network — influence, communities and citation paths"
      />

      <div className="grid gap-4 xl:grid-cols-[320px_1fr]">
        {/* Controls */}
        <div className="space-y-4">
          <Card className="p-4">
            <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-faint">Focus a paper</div>
            <div className="flex gap-2">
              <Input type="number" placeholder="Paper ID" value={inputId} onChange={(e) => setInputId(e.target.value)} />
              <Button onClick={loadPaper} icon={<Search size={14} />}>Load</Button>
            </div>
            <div className="mt-3 flex items-center gap-2">
              <span className="text-xs text-faint">Depth</span>
              <Select value={String(depth)} onChange={(e) => setDepth(Number(e.target.value))} className="w-20">
                <option value="1">1</option>
                <option value="2">2</option>
                <option value="3">3</option>
              </Select>
              <span className="text-xs text-faint">Layout</span>
              <Select value={layout} onChange={(e) => setLayout(e.target.value)} className="w-28">
                <option value="cose">Cose</option>
                <option value="breadthfirst">Layers</option>
                <option value="circle">Circle</option>
                <option value="grid">Grid</option>
              </Select>
            </div>
            {paperId && <div className="mt-3"><Badge tone="accent">Center: paper #{paperId}</Badge> <Badge tone="neutral">{nodes.length} nodes · {edges.length} edges</Badge></div>}
          </Card>

          {/* Shortest path */}
          <Card className="p-4">
            <div className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-faint"><Route size={13} /> Shortest citation path</div>
            <div className="flex gap-2">
              <Input placeholder="From paper ID" value={pathA} onChange={(e) => setPathA(e.target.value)} />
              <Input placeholder="To paper ID" value={pathB} onChange={(e) => setPathB(e.target.value)} />
              <Button variant="secondary" onClick={() => runPath()}>Find</Button>
            </div>
            {pathResult?.found && (
              <div className="mt-3 space-y-1">
                <div className="text-[11px] text-faint">Path length: {pathResult.length}</div>
                {pathResult.path.map((n: any, i: number) => (
                  <div key={i} className="flex items-center gap-1 text-[11px] text-muted">
                    <button className="truncate text-accent hover:underline" onClick={() => { setPaperId(n.id); setInputId(String(n.id)) }}>#{n.id}</button>
                    {i < pathResult.path.length - 1 && <ArrowRight size={10} className="shrink-0 text-faint" />}
                  </div>
                ))}
              </div>
            )}
          </Card>

          {/* Metrics */}
          <Card className="p-4">
            <CardHeader title="Network metrics" />
            <div className="grid grid-cols-2 gap-2 text-xs">
              {metrics && (
                <>
                  <Metric label="Nodes" value={metrics.nodes} />
                  <Metric label="Edges" value={metrics.edges} />
                  <Metric label="Avg degree" value={metrics.avg_degree} />
                  <Metric label="Density" value={metrics.density} />
                  <Metric label="Clustering" value={metrics.clustering} />
                  <Metric label="Components" value={metrics.connected_components} />
                </>
              )}
            </div>
          </Card>
        </div>

        {/* Graph + panels */}
        <div className="space-y-4">
          <Card className="overflow-hidden">
            <div className="h-[520px]">
              {graphLoading ? <div className="p-6"><SkeletonRows rows={4} /></div> : graph ? (
                <CytoscapeGraph nodes={nodes} edges={edges} height={520} layout={layout} />
              ) : (
                <div className="flex h-full items-center justify-center text-sm text-faint">Enter a paper ID to build its citation neighborhood.</div>
              )}
            </div>
          </Card>

          <div className="grid gap-4 lg:grid-cols-2">
            <Card className="p-4">
              <CardHeader title="Most influential papers" subtitle="PageRank over the citation graph" action={<GitFork size={14} className="text-faint" />} />
              <Table headers={['#', 'Paper', 'PR']}>
                {pagerank?.items.slice(0, 8).map((p, i) => (
                  <TRow key={p.id} onClick={() => { setPaperId(p.id); setInputId(String(p.id)) }}>
                    <TCell><span className="font-mono text-faint">{i + 1}</span></TCell>
                    <TCell className="max-w-[280px]"><div className="truncate">{p.label}</div><div className="text-[10px] text-faint">{p.year} · {p.citations} cites</div></TCell>
                    <TCell><span className="font-mono text-accent">{p.score.toFixed(4)}</span></TCell>
                  </TRow>
                ))}
              </Table>
            </Card>
            <Card className="p-4">
              <CardHeader title="Research communities" subtitle="Modularity clustering" action={<Users2 size={14} className="text-faint" />} />
              <div className="space-y-2">
                {communities?.items.slice(0, 5).map((c) => (
                  <div key={c.id} className="rounded-xl bg-line/5 p-3">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-semibold text-ink">Community {c.id + 1}</span>
                      <Badge tone="accent">{c.size} papers</Badge>
                    </div>
                    <div className="mt-1.5 flex flex-wrap gap-1">
                      {c.members.slice(0, 6).map((m: any) => (
                        <button key={m.id} className="rounded-md bg-raised px-1.5 py-0.5 text-[10px] text-muted transition hover:text-accent" onClick={() => { setPaperId(m.id); setInputId(String(m.id)) }}>
                          #{m.id}
                        </button>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          </div>
        </div>
      </div>
    </div>
  )
}

function Metric({ label, value }: { label: string; value: number | string }) {
  return (
    <div className="rounded-lg bg-line/5 px-3 py-2">
      <div className="text-[10px] uppercase tracking-wider text-faint">{label}</div>
      <div className="font-mono text-sm text-ink">{value}</div>
    </div>
  )
}
