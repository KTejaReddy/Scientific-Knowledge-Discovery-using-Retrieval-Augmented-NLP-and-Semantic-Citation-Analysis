import { useMemo, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Scale, Search, X, ArrowRight } from 'lucide-react'
import { get, post, apiErrorMessage } from '@/lib/api'
import { PageHeader, Card, CardHeader, Button, Input, Badge, Table, TRow, TCell, SkeletonRows, EmptyState } from '@/components/ui'
import { useToast } from '@/lib/toast'

export default function Compare() {
  const toast = useToast().push
  const [selected, setSelected] = useState<number[]>([])
  const [search, setSearch] = useState('')
  const [compareKey, setCompareKey] = useState(0)

  const { data: searchRes } = useQuery({
    queryKey: ['compare-search', search],
    queryFn: () => post<any>('/search/semantic', { query: search, mode: 'hybrid', filters: {}, page: 1, page_size: 6 }),
    enabled: search.trim().length > 1,
  })

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['compare', compareKey],
    queryFn: () => post<any>(`/compare?${selected.map((id) => `paper_ids=${id}`).join('&')}`),
    enabled: selected.length >= 2,
  })

  const runCompare = () => {
    if (selected.length < 2) return toast('error', 'Select at least 2 papers')
    setCompareKey((k) => k + 1)
  }

  const fields = data?.fields || ['objectives', 'methodology', 'datasets', 'results', 'advantages', 'limitations', 'future_work']

  return (
    <div>
      <PageHeader
        title="Paper Comparison"
        subtitle="Structured side-by-side comparison with an embedding similarity matrix"
        actions={
          <Button icon={<Scale size={15} />} onClick={runCompare} disabled={selected.length < 2}>
            Compare {selected.length || ''} papers
          </Button>
        }
      />

      {/* Paper picker */}
      <Card className="mb-4 p-4">
        <div className="relative mb-3">
          <Search size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-faint" />
          <Input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search papers to add to the comparison…" className="pl-10" />
        </div>
        <div className="flex flex-wrap gap-2">
          {selected.map((id) => <SelectedChip key={id} id={id} onRemove={() => setSelected((s) => s.filter((x) => x !== id))} />)}
        </div>
        {search.trim().length > 1 && searchRes?.items?.length > 0 && (
          <div className="mt-3 space-y-1.5 border-t border-line/10 pt-3">
            {searchRes.items.map((p: any) => (
              <button
                key={p.id}
                disabled={selected.includes(p.id)}
                onClick={() => { setSelected((s) => (s.includes(p.id) ? s : [...s, p.id])); setSearch('') }}
                className="flex w-full items-center justify-between gap-3 rounded-xl bg-line/5 px-3 py-2 text-left transition hover:bg-line/10 disabled:opacity-40"
              >
                <div className="min-w-0">
                  <div className="truncate text-xs font-medium text-ink">{p.title}</div>
                  <div className="text-[10px] text-faint">{p.authors[0]?.name} · {p.year} · {p.citation_count} cites</div>
                </div>
                <ArrowRight size={13} className="shrink-0 text-accent" />
              </button>
            ))}
          </div>
        )}
      </Card>

      {isLoading ? (
        <SkeletonRows rows={6} />
      ) : data ? (
        <div className="space-y-4">
          {/* Similarity matrix */}
          <Card className="p-5">
            <CardHeader title="Semantic Similarity Matrix" subtitle="Cosine similarity between abstract embeddings" />
            <div className="overflow-x-auto">
              <table className="w-full text-center text-xs">
                <thead>
                  <tr>
                    <th className="p-2" />
                    {data.papers.map((p: any, i: number) => <th key={i} className="max-w-[140px] truncate p-2 text-faint">#{i + 1}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {data.matrix.map((row: number[], i: number) => (
                    <tr key={i}>
                      <td className="max-w-[140px] truncate p-2 text-right text-faint">{data.papers[i].title.slice(0, 40)}</td>
                      {row.map((v: number, j: number) => (
                        <td key={j} className="p-1">
                          <span
                            className="inline-block w-full rounded-lg px-2 py-1.5 font-mono"
                            style={{ background: `rgb(99 102 241 / ${(v * 0.9 + 0.05).toFixed(2)})`, color: v > 0.55 ? '#fff' : '#cbd5e1' }}
                          >
                            {v.toFixed(2)}
                          </span>
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>

          {/* Comparison table */}
          <Card className="overflow-hidden">
            <Table headers={['Aspect', ...data.papers.map((_: any, i: number) => `Paper ${i + 1}`)]}>
              {fields.map((field: string) => (
                <TRow key={field}>
                  <TCell className="w-32 font-semibold capitalize text-muted">{field.replace('_', ' ')}</TCell>
                  {data.papers.map((p: any, i: number) => {
                    const values = p[field]
                    return (
                      <TCell key={i} className="max-w-[340px] align-top">
                        {Array.isArray(values) ? (
                          <ul className="space-y-1">
                            {values.slice(0, 3).map((v: string, vi: number) => (
                              <li key={vi} className="flex gap-1.5 text-xs leading-relaxed text-slate-400">
                                <span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-accent" />{v}
                              </li>
                            ))}
                            {!values.length && <span className="text-faint">—</span>}
                          </ul>
                        ) : (
                          <span className="text-xs text-slate-400">{values || '—'}</span>
                        )}
                      </TCell>
                    )
                  })}
                </TRow>
              ))}
            </Table>
          </Card>

          {/* Performance table */}
          <Card className="overflow-hidden">
            <Table headers={['Paper', 'Year', 'Citations', 'Venue', 'Topic']}>
              {data.papers.map((p: any, i: number) => (
                <TRow key={i}>
                  <TCell>
                    <div className="max-w-[380px] truncate font-medium text-ink">{p.title}</div>
                    <div className="text-[10px] text-faint">{p.authors.slice(0, 3).join(', ')}</div>
                  </TCell>
                  <TCell className="font-mono">{p.year}</TCell>
                  <TCell><Badge tone="accent">{p.citations}</Badge></TCell>
                  <TCell className="text-muted">{p.journal || '—'}</TCell>
                  <TCell><Badge tone="neutral">{p.topic || '—'}</Badge></TCell>
                </TRow>
              ))}
            </Table>
          </Card>
        </div>
      ) : (
        <EmptyState icon={<Scale size={24} />} title="Nothing to compare yet" message="Search for papers above, add 2–6, then hit Compare." />
      )}
    </div>
  )
}

function SelectedChip({ id, onRemove }: { id: number; onRemove: () => void }) {
  const { data } = useQuery({ queryKey: ['paper-mini', id], queryFn: () => get<any>(`/papers/${id}`), enabled: !!id })
  return (
    <span className="flex items-center gap-2 rounded-full border border-accent/30 bg-accent/10 px-3 py-1.5 text-xs text-accent">
      <span className="max-w-[200px] truncate">{data?.title || `Paper #${id}`}</span>
      <button onClick={onRemove}><X size={12} /></button>
    </span>
  )
}
