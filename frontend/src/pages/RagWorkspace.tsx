import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search, Database, Zap } from 'lucide-react'
import { post } from '@/lib/api'
import { PageHeader, Card, CardHeader, Button, Input, Select, Badge, Tabs, SkeletonRows, EmptyState, ScoreBar } from '@/components/ui'
import { PipelineFlow } from '@/components/graphs'
import { useToast } from '@/lib/toast'

export default function RagWorkspace() {
  const toast = useToast().push
  const [tab, setTab] = useState('pipeline')
  const [query, setQuery] = useState('')
  const [mode, setMode] = useState('hybrid')
  const [topK, setTopK] = useState(8)
  const [result, setResult] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  const { data: vectorStats } = useQuery({
    queryKey: ['vector-explorer'],
    queryFn: () => post<any>('/vector/explorer').catch(() => null),
  })

  const run = async () => {
    if (!query.trim()) return
    setLoading(true)
    try {
      const res = await post('/search/semantic', { query, mode, filters: {}, page: 1, page_size: topK })
      setResult(res)
    } catch {
      toast('error', 'Retrieval failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <PageHeader
        title="RAG Workspace"
        subtitle="Inspect the retrieval pipeline end-to-end — embeddings, chunking, fusion, reranking"
      />
      <Tabs
        tabs={[
          { key: 'pipeline', label: 'Pipeline' },
          { key: 'retrieval', label: 'Retrieval Explorer' },
        ]}
        active={tab}
        onChange={setTab}
      />

      {tab === 'pipeline' ? (
        <div className="mt-5 space-y-4">
          <Card className="overflow-hidden">
            <CardHeader
              title="Retrieval-Augmented Generation Pipeline"
              subtitle="From query to grounded answer — every stage is live in this deployment"
              action={<Badge tone="good"><Zap size={10} /> Live</Badge>}
            />
            <div className="h-[420px] w-full">
              <PipelineFlow />
            </div>
          </Card>
          <div className="grid gap-4 md:grid-cols-3">
            <Card className="p-4">
              <div className="flex items-center gap-2 text-sm font-semibold text-ink"><Database size={15} className="text-accent" /> Vector store</div>
              <p className="mt-2 font-mono text-2xl font-bold text-ink">10,000+</p>
              <p className="text-xs text-faint">papers embedded · {vectorStats?.dim || 384}-dim · {vectorStats?.backend || 'transformer'}</p>
            </Card>
            <Card className="p-4">
              <div className="flex items-center gap-2 text-sm font-semibold text-ink"><Search size={15} className="text-accent" /> Hybrid fusion</div>
              <p className="mt-2 text-xs leading-relaxed text-muted">60% vector similarity + 40% lexical overlap, then a log-scaled citation boost reranks authoritative work.</p>
            </Card>
            <Card className="p-4">
              <div className="flex items-center gap-2 text-sm font-semibold text-ink"><Zap size={15} className="text-accent" /> Grounding</div>
              <p className="mt-2 text-xs leading-relaxed text-muted">Prompts contain only retrieved chunks with [n] markers; the validator drops any citation that does not map to a retrieved paper.</p>
            </Card>
          </div>
        </div>
      ) : (
        <div className="mt-5 space-y-4">
          <Card className="p-4">
            <div className="flex flex-col gap-3 md:flex-row">
              <Input value={query} onChange={(e) => setQuery(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && run()} placeholder="Probe the retriever…" className="flex-1" />
              <Select value={mode} onChange={(e) => setMode(e.target.value)} className="w-36">
                <option value="hybrid">Hybrid</option>
                <option value="semantic">Semantic</option>
                <option value="keyword">Keyword</option>
                <option value="boolean">Boolean</option>
              </Select>
              <Select value={String(topK)} onChange={(e) => setTopK(Number(e.target.value))} className="w-28">
                {[4, 6, 8, 10, 15].map((k) => <option key={k} value={k}>top-{k}</option>)}
              </Select>
              <Button onClick={run} loading={loading}>Retrieve</Button>
            </div>
          </Card>
          {loading ? (
            <SkeletonRows rows={4} />
          ) : result ? (
            <div className="space-y-3">
              <div className="text-xs text-faint">{result.total} candidates · {result.latency_ms}ms · top score {(result.top_score * 100).toFixed(1)}%</div>
              {result.items.map((p: any, i: number) => (
                <Card key={p.id} className="p-4">
                  <div className="flex items-start justify-between gap-4">
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2">
                        <Badge tone="accent">rank #{i + 1}</Badge>
                        <Badge tone="neutral">{p.topic || 'General'}</Badge>
                      </div>
                      <div className="mt-1.5 text-sm font-semibold text-ink">{p.title}</div>
                      <div className="mt-1 text-[11px] text-faint">{p.authors[0]?.name}{p.authors.length > 1 ? ' et al.' : ''} · {p.year} · {p.citation_count} cites</div>
                    </div>
                    <div className="shrink-0">
                      <ScoreBar value={p.similarity || 0} />
                    </div>
                  </div>
                </Card>
              ))}
            </div>
          ) : (
            <EmptyState icon={<Search size={24} />} title="Probe the retriever" message="Run a query to inspect the fused scoring and ranking in detail." />
          )}
        </div>
      )}
    </div>
  )
}
