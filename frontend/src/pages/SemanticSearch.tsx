import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Search, History, Download, Sparkles, GitFork, Bookmark, X } from 'lucide-react'
import { get, post, apiErrorMessage } from '@/lib/api'
import type { SearchResult } from '@/lib/types'
import {
  PageHeader, Card, Button, Input, Select, Badge, SkeletonRows, EmptyState,
  Pagination, ScoreBar, Dialog,
} from '@/components/ui'
import { useToast } from '@/lib/toast'

const MODES = [
  { key: 'hybrid', label: 'Hybrid' },
  { key: 'semantic', label: 'Semantic' },
  { key: 'keyword', label: 'Keyword' },
  { key: 'boolean', label: 'Boolean' },
]

export default function SemanticSearch() {
  const [params, setParams] = useSearchParams()
  const toast = useToast().push
  const initialQuery = params.get('q') || ''
  const [query, setQuery] = useState(initialQuery)
  const [mode, setMode] = useState('hybrid')
  const [submitted, setSubmitted] = useState<string | null>(initialQuery || null)
  const [filters, setFilters] = useState({ year_from: '', year_to: '', min_citations: '', topic_id: '', journal_id: '', venue_type: '' })
  const [page, setPage] = useState(1)
  const [selected, setSelected] = useState<{ title: string; abstract: string } | null>(null)

  const { data, isLoading, isFetching, error } = useQuery({
    queryKey: ['search', submitted, mode, filters, page],
    queryFn: () =>
      post<SearchResult>('/search/semantic', {
        query: submitted,
        mode,
        filters: Object.fromEntries(Object.entries(filters).filter(([, v]) => v !== '')),
        page,
        page_size: 10,
      }),
    enabled: !!submitted,
  })
  const { data: options } = useQuery({ queryKey: ['search-options'], queryFn: () => get<any>('/search/options') })
  const { data: history } = useQuery({ queryKey: ['search-history'], queryFn: () => get<any>('/search/history') })

  const runSearch = () => {
    if (!query.trim()) return
    setSubmitted(query.trim())
    setPage(1)
    setParams({ q: query.trim() })
  }

  const exportCsv = async () => {
    const url = `/api/v1/export/search.csv?query=${encodeURIComponent(submitted || '')}&mode=${mode}`
    const token = localStorage.getItem('scilens_token')
    const resp = await fetch(url, { headers: { Authorization: `Bearer ${token}` } })
    const blob = await resp.blob()
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = 'search-results.csv'
    a.click()
  }

  return (
    <div>
      <PageHeader
        title="Semantic Search"
        subtitle="Transformer-embedding retrieval over 10,000+ papers with citation-boosted reranking"
      />

      {/* Search bar */}
      <Card className="p-4">
        <div className="flex flex-col gap-3 md:flex-row">
          <div className="relative flex-1">
            <Search size={17} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-faint" />
            <Input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && runSearch()}
              placeholder="Ask in natural language — e.g. “attention-based models for low-resource machine translation”"
              className="h-11 pl-10 text-sm"
            />
          </div>
          <div className="flex gap-2">
            <Select value={mode} onChange={(e) => setMode(e.target.value)} className="w-32">
              {MODES.map((m) => <option key={m.key} value={m.key}>{m.label}</option>)}
            </Select>
            <Button size="lg" onClick={runSearch} loading={isFetching}>Search</Button>
            <Button size="lg" variant="secondary" onClick={exportCsv} disabled={!data?.items.length}><Download size={15} /></Button>
          </div>
        </div>
        {/* Filters */}
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <Select value={filters.topic_id} onChange={(e) => setFilters({ ...filters, topic_id: e.target.value })} className="w-44">
            <option value="">All topics</option>
            {options?.topics?.map((t: any) => <option key={t.id} value={t.id}>{t.name}</option>)}
          </Select>
          <Select value={filters.venue_type} onChange={(e) => setFilters({ ...filters, venue_type: e.target.value })} className="w-32">
            <option value="">All venues</option>
            <option value="journal">Journal</option>
            <option value="conference">Conference</option>
            <option value="preprint">Preprint</option>
          </Select>
          <Input type="number" placeholder="Year ≥" value={filters.year_from} onChange={(e) => setFilters({ ...filters, year_from: e.target.value })} className="w-24" />
          <Input type="number" placeholder="Year ≤" value={filters.year_to} onChange={(e) => setFilters({ ...filters, year_to: e.target.value })} className="w-24" />
          <Input type="number" placeholder="Min cites" value={filters.min_citations} onChange={(e) => setFilters({ ...filters, min_citations: e.target.value })} className="w-24" />
        </div>
      </Card>

      {error && <div className="mt-4 rounded-xl border border-bad/30 bg-bad/10 p-4 text-sm text-bad">{apiErrorMessage(error)}</div>}

      <div className="mt-6 grid gap-6 lg:grid-cols-[1fr_300px]">
        {/* Results */}
        <div>
          {submitted && data && (
            <div className="mb-3 flex items-center justify-between text-xs text-faint">
              <span><strong className="text-ink">{data.total}</strong> results · <strong className="text-ink">{data.latency_ms}ms</strong> · top score <strong className="text-accent">{(data.top_score * 100).toFixed(1)}%</strong></span>
              <span className="font-mono">{mode} mode</span>
            </div>
          )}
          {isLoading ? (
            <SkeletonRows rows={6} />
          ) : !data?.items.length ? (
            <EmptyState icon={<Search size={24} />} title="No results" message="Try a different phrasing, remove filters, or switch retrieval mode." />
          ) : (
            <div className="space-y-3">
              {data.items.map((p, i) => (
                <Card key={p.id} hover className="p-4" onClick={() => setSelected({ title: p.title, abstract: p.abstract || p.summary })}>
                  <div className="flex items-start justify-between gap-4">
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-[11px] text-accent">#{i + 1}</span>
                        <Badge tone="accent">{Math.round((p.similarity || 0) * 100)}% match</Badge>
                        <Badge tone="neutral">{p.topic || 'General'}</Badge>
                        {p.venue_type === 'conference' && <Badge tone="info">{p.conference}</Badge>}
                      </div>
                      <h3 className="mt-1.5 text-sm font-semibold leading-snug text-ink hover:text-accent">{p.title}</h3>
                      <div className="mt-1 text-[11px] text-faint">
                        {p.authors.slice(0, 3).map((a) => a.name).join(', ')}{p.authors.length > 3 ? ' et al.' : ''} · {p.year} · {p.journal || '—'}
                      </div>
                      <p className="mt-2 line-clamp-2 text-xs leading-relaxed text-muted">{p.summary}</p>
                      {p.key_contributions?.length > 0 && (
                        <div className="mt-2 flex flex-wrap gap-1.5">
                          {p.key_contributions.slice(0, 2).map((c, ci) => (
                            <span key={ci} className="rounded-md bg-good/10 px-2 py-0.5 text-[10px] text-good">✦ {c.slice(0, 60)}</span>
                          ))}
                        </div>
                      )}
                    </div>
                    <div className="flex shrink-0 flex-col items-end gap-1.5">
                      <ScoreBar value={p.similarity || 0} />
                      <span className="flex items-center gap-1 font-mono text-xs text-accent"><GitFork size={12} /> {p.citation_count}</span>
                      <button className="flex items-center gap-1 text-[11px] text-faint transition hover:text-warn"><Bookmark size={11} /> Save</button>
                    </div>
                  </div>
                </Card>
              ))}
              <Pagination page={data.page} pages={data.pages} onPage={setPage} total={data.total} />
            </div>
          )}
        </div>

        {/* Sidebar: history */}
        <div className="space-y-4">
          <Card className="p-4">
            <div className="mb-3 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-faint"><History size={13} /> Recent searches</div>
            {!history?.items?.length ? (
              <p className="text-xs text-faint">No search history yet.</p>
            ) : (
              <div className="space-y-1">
                {history.items.map((h: any) => (
                  <button
                    key={h.id}
                    onClick={() => { setQuery(h.query); setSubmitted(h.query) }}
                    className="w-full rounded-lg bg-line/5 px-3 py-2 text-left transition hover:bg-line/10"
                  >
                    <div className="truncate text-xs text-ink">{h.query}</div>
                    <div className="mt-0.5 text-[10px] text-faint">{h.mode} · {h.result_count} results · {h.latency_ms}ms</div>
                  </button>
                ))}
              </div>
            )}
          </Card>
          <Card className="p-4">
            <div className="mb-2 flex items-center gap-2 text-xs font-semibold text-accent"><Sparkles size={13} /> Pro tip</div>
            <p className="text-xs leading-relaxed text-muted">
              Use <strong className="text-ink">Boolean mode</strong> with AND / OR / NOT for precise queries,
              or <strong className="text-ink">Semantic mode</strong> for concept-level matching. Citation boosting
              lifts well-cited, authoritative papers in hybrid mode.
            </p>
          </Card>
        </div>
      </div>

      <Dialog open={!!selected} onClose={() => setSelected(null)} title={selected?.title} wide>
        <p className="text-sm leading-relaxed text-slate-400">{selected?.abstract}</p>
      </Dialog>
    </div>
  )
}
