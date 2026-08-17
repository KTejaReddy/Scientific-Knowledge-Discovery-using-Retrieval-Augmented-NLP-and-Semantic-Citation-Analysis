import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { FolderOpen, Plus, Trash2, X } from 'lucide-react'
import { get, post, del, apiErrorMessage } from '@/lib/api'
import { PageHeader, Card, Button, Input, Dialog, Badge, SkeletonRows, EmptyState, Tabs } from '@/components/ui'
import { useToast } from '@/lib/toast'

export default function Collections() {
  const toast = useToast().push
  const qc = useQueryClient()
  const [createOpen, setCreateOpen] = useState(false)
  const [name, setName] = useState('')
  const [desc, setDesc] = useState('')
  const [activeId, setActiveId] = useState<number | null>(null)
  const [addSearch, setAddSearch] = useState('')

  const { data, isLoading } = useQuery({ queryKey: ['collections'], queryFn: () => get<{ items: any[] }>('/workspace/collections') })
  const { data: searchRes } = useQuery({
    queryKey: ['collection-search', addSearch],
    queryFn: () => post<any>('/search/semantic', { query: addSearch, mode: 'hybrid', filters: {}, page: 1, page_size: 5 }),
    enabled: addSearch.trim().length > 1,
  })

  const create = useMutation({
    mutationFn: () => post('/workspace/collections', { name, description: desc, paper_ids: [] }),
    onSuccess: () => {
      toast('success', 'Collection created')
      setCreateOpen(false)
      setName('')
      setDesc('')
      qc.invalidateQueries({ queryKey: ['collections'] })
    },
    onError: (e) => toast('error', 'Failed', apiErrorMessage(e)),
  })

  const removeCollection = useMutation({
    mutationFn: (id: number) => del(`/workspace/collections/${id}`),
    onSuccess: () => {
      toast('info', 'Collection deleted')
      qc.invalidateQueries({ queryKey: ['collections'] })
    },
  })

  const addPaper = async (collectionId: number, paperId: number) => {
    try {
      await post(`/workspace/collections/${collectionId}/papers?paper_id=${paperId}`)
      toast('success', 'Added to collection')
      qc.invalidateQueries({ queryKey: ['collections'] })
    } catch {
      toast('error', 'Failed to add')
    }
  }

  const active = data?.items.find((c) => c.id === activeId)

  return (
    <div>
      <PageHeader
        title="Collections"
        subtitle="Organize papers into themed folders"
        actions={<Button icon={<Plus size={15} />} onClick={() => setCreateOpen(true)}>New Collection</Button>}
      />

      {isLoading ? (
        <SkeletonRows rows={4} />
      ) : !data?.items?.length ? (
        <EmptyState icon={<FolderOpen size={24} />} title="No collections yet" message="Create a folder and start grouping papers by project, topic or paper section." />
      ) : (
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {data.items.map((c) => (
            <Card key={c.id} hover className="p-4">
              <div className="flex items-start justify-between">
                <button onClick={() => setActiveId(c.id)} className="flex items-center gap-2 text-left">
                  <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-accent/15 text-accent"><FolderOpen size={16} /></span>
                  <div>
                    <div className="text-sm font-semibold text-ink">{c.name}</div>
                    <div className="text-[11px] text-faint">{c.paper_ids?.length || 0} papers</div>
                  </div>
                </button>
                <button className="text-faint transition hover:text-bad" onClick={() => removeCollection.mutate(c.id)}><Trash2 size={14} /></button>
              </div>
              {c.description && <p className="mt-2 text-xs text-muted">{c.description}</p>}
              <div className="mt-3 flex flex-wrap gap-1">
                {(c.papers || []).slice(0, 3).map((p: any) => (
                  <span key={p.id} className="truncate rounded-md bg-raised px-2 py-1 text-[10px] text-faint" style={{ maxWidth: 120 }}>{p.title}</span>
                ))}
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Collection detail */}
      <Dialog open={!!active} onClose={() => setActiveId(null)} title={active?.name} wide>
        {active && (
          <div className="space-y-4">
            <div className="flex flex-wrap gap-2">
              <Badge tone="accent">{active.paper_ids?.length || 0} papers</Badge>
              <Badge tone={active.is_public ? 'good' : 'neutral'}>{active.is_public ? 'Public' : 'Private'}</Badge>
            </div>
            <div className="relative">
              <Input value={addSearch} onChange={(e) => setAddSearch(e.target.value)} placeholder="Search papers to add…" />
            </div>
            {addSearch.trim().length > 1 && searchRes?.items?.length > 0 && (
              <div className="space-y-1.5">
                {searchRes.items.map((p: any) => (
                  <button
                    key={p.id}
                    onClick={() => addPaper(active.id, p.id)}
                    className="flex w-full items-center justify-between rounded-xl bg-line/5 px-3 py-2 text-left text-xs transition hover:bg-line/10"
                  >
                    <span className="truncate text-ink">{p.title}</span>
                    <Plus size={13} className="shrink-0 text-accent" />
                  </button>
                ))}
              </div>
            )}
            <div className="max-h-80 space-y-2 overflow-y-auto">
              {(active.papers || []).map((p: any) => (
                <div key={p.id} className="flex items-center justify-between rounded-xl border border-line/10 p-3">
                  <div className="min-w-0">
                    <div className="truncate text-xs font-medium text-ink">{p.title}</div>
                    <div className="text-[10px] text-faint">{p.year} · {p.citation_count} cites</div>
                  </div>
                  <button
                    className="text-faint transition hover:text-bad"
                    onClick={async () => {
                      await del(`/workspace/collections/${active.id}/papers/${p.id}`)
                      qc.invalidateQueries({ queryKey: ['collections'] })
                    }}
                  ><X size={13} /></button>
                </div>
              ))}
            </div>
          </div>
        )}
      </Dialog>

      <Dialog open={createOpen} onClose={() => setCreateOpen(false)} title="New collection">
        <div className="space-y-4">
          <div>
            <div className="mb-1.5 text-xs font-medium text-muted">Name *</div>
            <Input value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. Transformers — Related Work" />
          </div>
          <div>
            <div className="mb-1.5 text-xs font-medium text-muted">Description</div>
            <Input value={desc} onChange={(e) => setDesc(e.target.value)} placeholder="Optional note about this folder" />
          </div>
          <Button className="w-full" disabled={!name.trim()} onClick={() => create.mutate()} loading={create.isPending}>Create</Button>
        </div>
      </Dialog>
    </div>
  )
}
