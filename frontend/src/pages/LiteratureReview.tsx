import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { Newspaper, Download, FileText, Loader2, Sparkles } from 'lucide-react'
import { get, post, apiErrorMessage } from '@/lib/api'
import { PageHeader, Card, CardHeader, Button, Input, Select, Badge, SkeletonRows, EmptyState, Tabs } from '@/components/ui'
import { Markdown } from '@/components/markdown'
import { useToast } from '@/lib/toast'

export default function LiteratureReview() {
  const toast = useToast().push
  const [tab, setTab] = useState('new')
  const [scope, setScope] = useState('')
  const [focus, setFocus] = useState('')
  const [nPapers, setNPapers] = useState(20)
  const [activeId, setActiveId] = useState<number | null>(null)

  const { data: saved } = useQuery({ queryKey: ['reviews'], queryFn: () => get<{ items: any[] }>('/reviews') })
  const { data: active } = useQuery({
    queryKey: ['review', activeId],
    queryFn: () => get<any>(`/reviews/${activeId}`),
    enabled: !!activeId,
  })

  const generate = useMutation({
    mutationFn: () => post<any>('/reviews', { scope, focus, n_papers: nPapers }),
    onSuccess: (res) => {
      toast('success', 'Literature review generated', `${res.sections.length} sections`)
      setActiveId(res.id)
      setTab('view')
    },
    onError: (e) => toast('error', 'Generation failed', apiErrorMessage(e)),
  })

  const exportReview = async (format: string) => {
    if (!activeId) return
    const token = localStorage.getItem('scilens_token')
    const resp = await fetch(`/api/v1/export/reviews/${activeId}/export?format=${format}`, { headers: { Authorization: `Bearer ${token}` } })
    if (!resp.ok) {
      const body = await resp.json().catch(() => null)
      toast('error', 'Export failed', body?.detail || 'Try Markdown format')
      return
    }
    const blob = await resp.blob()
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = resp.headers.get('content-disposition')?.match(/filename="?([^"]+)"?/)?.[1] || `review.${format === 'markdown' ? 'md' : format}`
    a.click()
  }

  return (
    <div>
      <PageHeader
        title="AI Literature Review"
        subtitle="Structured, citation-grounded literature reviews — export to Markdown, DOCX or PDF"
      />
      <Tabs
        tabs={[
          { key: 'new', label: 'Generate' },
          { key: 'view', label: 'Review', count: active ? 1 : 0 },
          { key: 'saved', label: 'Saved', count: saved?.items?.length || 0 },
        ]}
        active={tab}
        onChange={setTab}
      />

      {tab === 'new' && (
        <div className="mt-5 grid gap-4 lg:grid-cols-2">
          <Card className="p-5">
            <CardHeader title="Review scope" subtitle="Describe the research area to review" />
            <div className="space-y-4">
              <div>
                <div className="mb-1.5 text-xs font-medium text-muted">Research scope *</div>
                <Input value={scope} onChange={(e) => setScope(e.target.value)} placeholder="e.g. retrieval-augmented generation for biomedical NLP" />
              </div>
              <div>
                <div className="mb-1.5 text-xs font-medium text-muted">Focus (optional)</div>
                <Input value={focus} onChange={(e) => setFocus(e.target.value)} placeholder="e.g. low-resource settings, evaluation protocols" />
              </div>
              <div>
                <div className="mb-1.5 text-xs font-medium text-muted">Papers to synthesize</div>
                <Select value={String(nPapers)} onChange={(e) => setNPapers(Number(e.target.value))}>
                  {[10, 15, 20, 30, 40, 50].map((n) => <option key={n} value={n}>{n} papers</option>)}
                </Select>
              </div>
              <Button className="w-full" onClick={() => generate.mutate()} loading={generate.isPending} icon={<Sparkles size={15} />}>
                Generate Literature Review
              </Button>
              <div className="rounded-xl bg-line/5 p-3 text-[11px] leading-relaxed text-faint">
                Sections: Introduction · Related Work · Methodologies & Benchmarks · Comparative Analysis ·
                Strengths · Limitations · Research Gaps · Future Scope · References — all citations grounded in the corpus.
              </div>
            </div>
          </Card>
          <Card className="p-5">
            <CardHeader title="What you get" />
            <div className="space-y-3">
              {[
                ['📚', 'Thematic clustering of related work with numbered references'],
                ['⚖️', 'Comparative table of the most influential retrieved papers'],
                ['🔬', 'Dominant methods and benchmark datasets mined from abstracts'],
                ['💡', 'Automatically detected research gaps with suggested directions'],
                ['🧭', 'Future-scope statements mined from the top papers'],
              ].map(([icon, text], i) => (
                <div key={i} className="flex items-start gap-3 rounded-xl border border-line/10 p-3">
                  <span className="text-lg">{icon}</span>
                  <span className="text-xs leading-relaxed text-muted">{text}</span>
                </div>
              ))}
            </div>
          </Card>
        </div>
      )}

      {tab === 'view' && (
        <div className="mt-5 space-y-4">
          {generate.isPending ? (
            <Card className="p-6 text-center">
              <Loader2 size={22} className="mx-auto animate-spin text-accent" />
              <p className="mt-3 text-sm text-muted">Retrieving papers, mining methods, detecting gaps…</p>
            </Card>
          ) : active ? (
            <>
              <Card className="p-5">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h2 className="text-lg font-bold text-ink">{active.title}</h2>
                    <p className="mt-0.5 text-xs text-faint">Scope: {active.scope}</p>
                  </div>
                  <div className="flex gap-2">
                    <Button size="sm" variant="secondary" icon={<Download size={13} />} onClick={() => exportReview('markdown')}>MD</Button>
                    <Button size="sm" variant="secondary" icon={<FileText size={13} />} onClick={() => exportReview('docx')}>DOCX</Button>
                    <Button size="sm" variant="secondary" icon={<FileText size={13} />} onClick={() => exportReview('pdf')}>PDF</Button>
                  </div>
                </div>
              </Card>
              <Card className="p-6">
                {active.sections?.map((s: any, i: number) => (
                  <div key={i} className="mb-6">
                    <h3 className="mb-2 text-sm font-bold uppercase tracking-wider text-accent">{s.heading}</h3>
                    <div className="text-sm leading-relaxed text-slate-300"><Markdown text={s.body} /></div>
                  </div>
                ))}
              </Card>
            </>
          ) : (
            <EmptyState icon={<Newspaper size={24} />} title="No review generated yet" />
          )}
        </div>
      )}

      {tab === 'saved' && (
        <div className="mt-5 grid gap-3">
          {!saved?.items?.length ? (
            <EmptyState icon={<Newspaper size={24} />} title="No saved reviews" message="Generate a review to see it here." />
          ) : (
            saved.items.map((r) => (
              <Card key={r.id} hover className="flex items-center justify-between p-4" onClick={() => { setActiveId(r.id); setTab('view') }}>
                <div className="min-w-0">
                  <div className="truncate text-sm font-semibold text-ink">{r.title}</div>
                  <div className="mt-0.5 text-[11px] text-faint">{r.n_papers} papers · {r.created_at?.slice(0, 10)}</div>
                </div>
                <Badge tone="good">{r.status}</Badge>
              </Card>
            ))
          )}
        </div>
      )}
    </div>
  )
}
