import { useEffect, useMemo, useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useSearchParams } from 'react-router-dom'
import { Upload, FileText, GitFork, Plus, Download, Trash2 } from 'lucide-react'
import { get, post, del, upload, apiErrorMessage } from '@/lib/api'
import type { Paper, Paginated } from '@/lib/types'
import {
  PageHeader, Card, Button, Input, Select, Badge, Table, TRow, TCell, SkeletonRows,
  EmptyState, Pagination, Dialog, Field, ScoreBar,
} from '@/components/ui'
import { useToast } from '@/lib/toast'

export default function Papers() {
  const toast = useToast().push
  const qc = useQueryClient()
  const [params, setParams] = useSearchParams()
  const [page, setPage] = useState(1)
  const [q, setQ] = useState('')
  const [yearFrom, setYearFrom] = useState('')
  const [yearTo, setYearTo] = useState('')
  const [topicId, setTopicId] = useState('')
  const [venue, setVenue] = useState('')
  const [minCit, setMinCit] = useState('')
  const [detailId, setDetailId] = useState<number | null>(Number(params.get('id')) || null)
  const [uploadOpen, setUploadOpen] = useState(false)
  const [createOpen, setCreateOpen] = useState(false)
  const [uploading, setUploading] = useState(false)

  const { data, isLoading } = useQuery({
    queryKey: ['papers', page, q, yearFrom, yearTo, topicId, venue, minCit],
    queryFn: () =>
      get<Paginated<Paper>>('/papers', {
        page, page_size: 12, q: q || undefined, year_from: yearFrom || undefined,
        year_to: yearTo || undefined, topic_id: topicId || undefined,
        venue_type: venue || undefined, min_citations: minCit || undefined,
      }),
  })
  const { data: options } = useQuery({ queryKey: ['search-options'], queryFn: () => get<any>('/search/options') })
  const { data: detail } = useQuery({
    queryKey: ['paper', detailId],
    queryFn: () => get<any>(`/papers/${detailId}`),
    enabled: !!detailId,
  })

  const deletePaper = useMutation({
    mutationFn: (id: number) => del(`/papers/${id}`),
    onSuccess: () => {
      toast('success', 'Paper deleted')
      qc.invalidateQueries({ queryKey: ['papers'] })
    },
    onError: (e) => toast('error', 'Delete failed', apiErrorMessage(e)),
  })

  const handleUpload = async (file: File) => {
    setUploading(true)
    try {
      const fd = new FormData()
      fd.append('file', file)
      const created = await upload<Paper>('/papers/upload', fd)
      toast('success', 'Paper indexed', created.title.slice(0, 80))
      setDetailId(created.id)
      setUploadOpen(false)
      qc.invalidateQueries({ queryKey: ['papers'] })
      qc.invalidateQueries({ queryKey: ['dashboard'] })
    } catch (e) {
      toast('error', 'Upload failed', apiErrorMessage(e))
    } finally {
      setUploading(false)
    }
  }

  const filters = useMemo(
    () => (
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <Input placeholder="Search title or abstract…" value={q} onChange={(e) => setQ(e.target.value)} className="w-56" />
        <Select value={topicId} onChange={(e) => setTopicId(e.target.value)} className="w-44">
          <option value="">All topics</option>
          {options?.topics?.map((t: any) => <option key={t.id} value={t.id}>{t.name}</option>)}
        </Select>
        <Select value={venue} onChange={(e) => setVenue(e.target.value)} className="w-36">
          <option value="">All venues</option>
          <option value="journal">Journal</option>
          <option value="conference">Conference</option>
          <option value="preprint">Preprint</option>
        </Select>
        <Input type="number" placeholder="Min cites" value={minCit} onChange={(e) => setMinCit(e.target.value)} className="w-24" />
        <Input type="number" placeholder="Year ≥" value={yearFrom} onChange={(e) => setYearFrom(e.target.value)} className="w-24" />
        <Input type="number" placeholder="Year ≤" value={yearTo} onChange={(e) => setYearTo(e.target.value)} className="w-24" />
        <Button variant="secondary" size="sm" onClick={() => { setQ(''); setTopicId(''); setVenue(''); setMinCit(''); setYearFrom(''); setYearTo('') }}>Clear</Button>
      </div>
    ),
    [q, topicId, venue, minCit, yearFrom, yearTo, options],
  )

  return (
    <div>
      <PageHeader
        title="Paper Repository"
        subtitle={`${data?.total?.toLocaleString() ?? '…'} papers indexed · upload PDFs, manage metadata, explore full text`}
        actions={
          <>
            <Button variant="secondary" icon={<Plus size={15} />} onClick={() => setCreateOpen(true)}>Add Paper</Button>
            <Button icon={<Upload size={15} />} onClick={() => setUploadOpen(true)}>Upload PDF</Button>
          </>
        }
      />

      {filters}

      <Card className="overflow-hidden">
        {isLoading ? (
          <div className="p-4"><SkeletonRows rows={8} /></div>
        ) : !data?.items.length ? (
          <EmptyState icon={<FileText size={24} />} title="No papers found" message="Adjust filters or upload a PDF to grow the corpus." />
        ) : (
          <Table headers={['Title', 'Year', 'Venue', 'Topic', 'Authors', 'Citations', '']}>
            {data.items.map((p) => (
              <TRow key={p.id} onClick={() => setDetailId(p.id)}>
                <TCell className="max-w-[340px]">
                  <div className="truncate font-medium text-ink">{p.title}</div>
                  <div className="mt-0.5 flex gap-1.5">
                    {p.keywords.slice(0, 2).map((k) => <Badge key={k} tone="neutral">{k}</Badge>)}
                  </div>
                </TCell>
                <TCell><span className="font-mono">{p.year}</span></TCell>
                <TCell><Badge tone={p.venue_type === 'journal' ? 'info' : p.venue_type === 'conference' ? 'accent' : 'neutral'}>{p.venue_type}</Badge></TCell>
                <TCell className="text-muted">{p.topic || '—'}</TCell>
                <TCell className="max-w-[180px] truncate text-muted">{p.authors.slice(0, 2).map((a) => a.name).join(', ')}{p.authors.length > 2 ? ' et al.' : ''}</TCell>
                <TCell><span className="flex items-center gap-1 font-mono text-accent"><GitFork size={12} /> {p.citation_count}</span></TCell>
                <TCell>
                  <button
                    className="text-faint transition hover:text-bad"
                    onClick={(e) => { e.stopPropagation(); deletePaper.mutate(p.id) }}
                  ><Trash2 size={14} /></button>
                </TCell>
              </TRow>
            ))}
          </Table>
        )}
        {data && <div className="px-4 pb-3"><Pagination page={data.page} pages={data.pages} onPage={setPage} total={data.total} /></div>}
      </Card>

      {/* --------------------------- Upload dialog ---------------------------- */}
      <Dialog open={uploadOpen} onClose={() => setUploadOpen(false)} title="Upload PDF">
        <DropZone uploading={uploading} onFile={handleUpload} />
      </Dialog>

      {/* --------------------------- Create dialog ---------------------------- */}
      <Dialog open={createOpen} onClose={() => setCreateOpen(false)} title="Add paper by metadata">
        <CreatePaperForm onDone={(id) => { setCreateOpen(false); setDetailId(id); qc.invalidateQueries({ queryKey: ['papers'] }) }} />
      </Dialog>

      {/* --------------------------- Detail drawer ---------------------------- */}
      <Dialog open={!!detailId} onClose={() => setDetailId(null)} title={detail?.title || 'Paper'} wide>
        {detail ? <PaperDetail paper={detail} /> : <SkeletonRows rows={6} />}
      </Dialog>
    </div>
  )
}

function DropZone({ uploading, onFile }: { uploading: boolean; onFile: (f: File) => void }) {
  const [drag, setDrag] = useState(false)
  return (
    <div>
      <label
        onDragOver={(e) => { e.preventDefault(); setDrag(true) }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); const f = e.dataTransfer.files?.[0]; if (f) onFile(f) }}
        className={`flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed py-12 text-center transition ${drag ? 'border-accent bg-accent/10' : 'border-line/20 hover:border-accent/40'}`}
      >
        <div className="gradient-bg flex h-12 w-12 items-center justify-center rounded-2xl text-white shadow-glow"><Upload size={20} /></div>
        <div className="mt-3 text-sm font-semibold text-ink">{uploading ? 'Indexing & embedding…' : 'Drop a PDF here or click to browse'}</div>
        <div className="mt-1 text-xs text-faint">Parsed → cleaned → chunked → embedded → searchable</div>
        <input type="file" accept="application/pdf" className="hidden" disabled={uploading} onChange={(e) => { const f = e.target.files?.[0]; if (f) onFile(f) }} />
      </label>
    </div>
  )
}

function CreatePaperForm({ onDone }: { onDone: (id: number) => void }) {
  const toast = useToast().push
  const [form, setForm] = useState({ title: '', abstract: '', year: new Date().getFullYear(), doi: '', authors: '', venue_type: 'journal', conference: '', keywords: '' })
  const [saving, setSaving] = useState(false)
  const save = async () => {
    if (form.title.trim().length < 3) return toast('error', 'Title is required')
    setSaving(true)
    try {
      const created = await post<Paper>('/papers', {
        title: form.title, abstract: form.abstract, year: Number(form.year), doi: form.doi,
        authors: form.authors.split(',').map((s) => s.trim()).filter(Boolean),
        venue_type: form.venue_type, conference: form.conference,
        keywords: form.keywords.split(',').map((s) => s.trim()).filter(Boolean),
      })
      toast('success', 'Paper added & indexed')
      onDone(created.id)
    } catch (e) {
      toast('error', 'Failed to add paper', apiErrorMessage(e))
    } finally {
      setSaving(false)
    }
  }
  return (
    <div className="space-y-4">
      <Field label="Title *"><Input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} /></Field>
      <Field label="Abstract"><textarea className="min-h-[110px] w-full rounded-lg border border-line/15 bg-raised/60 px-3 py-2.5 text-sm text-ink focus:border-accent/60 focus:outline-none" value={form.abstract} onChange={(e) => setForm({ ...form, abstract: e.target.value })} /></Field>
      <div className="grid grid-cols-2 gap-3">
        <Field label="Year"><Input type="number" value={form.year} onChange={(e) => setForm({ ...form, year: Number(e.target.value) })} /></Field>
        <Field label="DOI"><Input placeholder="10.xxxx/xxxx" value={form.doi} onChange={(e) => setForm({ ...form, doi: e.target.value })} /></Field>
        <Field label="Authors (comma separated)"><Input placeholder="Ada Lovelace, Grace Hopper" value={form.authors} onChange={(e) => setForm({ ...form, authors: e.target.value })} /></Field>
        <Field label="Venue"><Select value={form.venue_type} onChange={(e) => setForm({ ...form, venue_type: e.target.value })}><option value="journal">Journal</option><option value="conference">Conference</option><option value="preprint">Preprint</option></Select></Field>
      </div>
      <Field label="Keywords (comma separated)"><Input placeholder="nlp, embeddings" value={form.keywords} onChange={(e) => setForm({ ...form, keywords: e.target.value })} /></Field>
      <Button loading={saving} className="w-full" onClick={save}>Add & Index</Button>
    </div>
  )
}

function PaperDetail({ paper }: { paper: any }) {
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap gap-2">
        <Badge tone="accent">{paper.topic || 'General'}</Badge>
        <Badge tone="info">{paper.venue_type} · {paper.year}</Badge>
        <Badge tone="good"><GitFork size={10} /> {paper.citation_count} citations</Badge>
        {paper.doi && <Badge tone="neutral">DOI {paper.doi}</Badge>}
      </div>
      <div>
        <div className="mb-1.5 text-xs font-semibold uppercase tracking-wider text-faint">Authors</div>
        <div className="flex flex-wrap gap-2">
          {paper.authors.map((a: any) => <Badge key={a.id} tone="info">{a.name}</Badge>)}
        </div>
      </div>
      {paper.summary && (
        <div>
          <div className="mb-1.5 text-xs font-semibold uppercase tracking-wider text-faint">Summary</div>
          <p className="text-sm leading-relaxed text-muted">{paper.summary}</p>
        </div>
      )}
      {paper.abstract && (
        <div>
          <div className="mb-1.5 text-xs font-semibold uppercase tracking-wider text-faint">Abstract</div>
          <p className="text-sm leading-relaxed text-slate-400">{paper.abstract}</p>
        </div>
      )}
      {paper.key_contributions?.length > 0 && (
        <div>
          <div className="mb-1.5 text-xs font-semibold uppercase tracking-wider text-faint">Key contributions</div>
          <ul className="space-y-1.5">
            {paper.key_contributions.map((c: string, i: number) => (
              <li key={i} className="flex gap-2 text-sm text-muted"><span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-good" />{c}</li>
            ))}
          </ul>
        </div>
      )}
      <div className="grid gap-4 md:grid-cols-2">
        <div>
          <div className="mb-1.5 text-xs font-semibold uppercase tracking-wider text-faint">References ({paper.references?.length || 0})</div>
          <div className="max-h-52 space-y-1.5 overflow-y-auto pr-2">
            {paper.references?.map((r: any) => (
              <button key={r.id} className="block w-full truncate rounded-lg bg-line/5 px-3 py-1.5 text-left text-xs text-muted transition hover:text-accent" onClick={() => window.open(`/papers?id=${r.id}`, '_blank')}>
                {r.title} <span className="text-faint">({r.year})</span>
              </button>
            ))}
          </div>
        </div>
        <div>
          <div className="mb-1.5 text-xs font-semibold uppercase tracking-wider text-faint">Citing papers ({paper.citing_papers?.length || 0})</div>
          <div className="max-h-52 space-y-1.5 overflow-y-auto pr-2">
            {paper.citing_papers?.map((r: any) => (
              <button key={r.id} className="block w-full truncate rounded-lg bg-line/5 px-3 py-1.5 text-left text-xs text-muted transition hover:text-accent" onClick={() => window.open(`/papers?id=${r.id}`, '_blank')}>
                {r.title} <span className="text-faint">({r.year})</span>
              </button>
            ))}
          </div>
        </div>
      </div>
      <div className="flex gap-2">
        <Button size="sm" variant="secondary" icon={<Download size={13} />} onClick={() => { const blob = new Blob([paper.abstract || paper.summary || ''], { type: 'text/plain' }); const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `paper-${paper.id}.txt`; a.click() }}>Export text</Button>
      </div>
    </div>
  )
}
