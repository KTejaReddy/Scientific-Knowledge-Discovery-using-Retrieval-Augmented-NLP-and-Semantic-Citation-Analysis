import { useMemo, useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { NotebookPen, StickyNote, ListTodo, Brain, Plus, Trash2, Pin, Link2, X } from 'lucide-react'
import { get, post, del, put, apiErrorMessage } from '@/lib/api'
import type { GraphNode, GraphEdge } from '@/lib/types'
import { PageHeader, Card, CardHeader, Button, Input, Textarea, Badge, Tabs, SkeletonRows, EmptyState, Dialog } from '@/components/ui'
import { CytoscapeGraph } from '@/components/graphs'
import { useToast } from '@/lib/toast'

export default function Workspace() {
  const [tab, setTab] = useState('notes')
  const [noteOpen, setNoteOpen] = useState(false)
  const [taskOpen, setTaskOpen] = useState(false)
  const [mapOpen, setMapOpen] = useState(false)
  const [noteDraft, setNoteDraft] = useState({ title: '', content: '' })
  const [taskDraft, setTaskDraft] = useState({ title: '', priority: 'medium', project: 'Research' })
  const [mapDraft, setMapDraft] = useState({ title: '' })

  return (
    <div>
      <PageHeader
        title="AI Workspace"
        subtitle="Notes, task lists and mind maps — your personal research operations center"
      />
      <Tabs
        tabs={[
          { key: 'notes', label: 'Notes', count: 0 },
          { key: 'tasks', label: 'Tasks' },
          { key: 'mindmaps', label: 'Mind Maps' },
        ]}
        active={tab}
        onChange={setTab}
      />
      <div className="mt-5">
        {tab === 'notes' && (
          <NotesPanel open={noteOpen} setOpen={setNoteOpen} draft={noteDraft} setDraft={setNoteDraft} />
        )}
        {tab === 'tasks' && (
          <TasksPanel open={taskOpen} setOpen={setTaskOpen} draft={taskDraft} setDraft={setTaskDraft} />
        )}
        {tab === 'mindmaps' && (
          <MindMapsPanel open={mapOpen} setOpen={setMapOpen} draft={mapDraft} setDraft={setMapDraft} />
        )}
      </div>
    </div>
  )
}

/* -------------------------------- Notes ---------------------------------- */
function NotesPanel({ open, setOpen, draft, setDraft }: any) {
  const qc = useQueryClient()
  const toast = useToast().push
  const { data, isLoading } = useQuery({ queryKey: ['notes'], queryFn: () => get<{ items: any[] }>('/workspace/notes') })

  const create = useMutation({
    mutationFn: () => post('/workspace/notes', draft),
    onSuccess: () => { setOpen(false); setDraft({ title: '', content: '' }); qc.invalidateQueries({ queryKey: ['notes'] }); toast('success', 'Note saved') },
    onError: (e) => toast('error', 'Failed', apiErrorMessage(e)),
  })
  const remove = useMutation({
    mutationFn: (id: number) => del(`/workspace/notes/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['notes'] }),
  })

  return (
    <div>
      <div className="mb-4 flex justify-end">
        <Button icon={<Plus size={15} />} onClick={() => setOpen(true)}>New Note</Button>
      </div>
      {isLoading ? (
        <SkeletonRows rows={4} />
      ) : !data?.items?.length ? (
        <EmptyState icon={<StickyNote size={24} />} title="No notes" message="Capture ideas, reading notes and experiment plans here." />
      ) : (
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {data.items.map((n) => (
            <Card key={n.id} hover className="p-4">
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-2">
                  {n.pinned && <Pin size={13} className="text-warn" />}
                  <span className="text-sm font-semibold text-ink">{n.title}</span>
                </div>
                <button className="text-faint transition hover:text-bad" onClick={() => remove.mutate(n.id)}><Trash2 size={13} /></button>
              </div>
              <p className="mt-2 line-clamp-4 whitespace-pre-wrap text-xs leading-relaxed text-muted">{n.content}</p>
              {n.tags?.length > 0 && (
                <div className="mt-3 flex flex-wrap gap-1">
                  {n.tags.map((t: string) => <Badge key={t} tone="neutral">#{t}</Badge>)}
                </div>
              )}
            </Card>
          ))}
        </div>
      )}
      <Dialog open={open} onClose={() => setOpen(false)} title="New note">
        <div className="space-y-3">
          <Input placeholder="Title" value={draft.title} onChange={(e) => setDraft({ ...draft, title: e.target.value })} />
          <Textarea placeholder="Write your note…" value={draft.content} onChange={(e) => setDraft({ ...draft, content: e.target.value })} className="min-h-[160px]" />
          <Button className="w-full" disabled={!draft.title.trim()} onClick={() => create.mutate()} loading={create.isPending}>Save note</Button>
        </div>
      </Dialog>
    </div>
  )
}

/* -------------------------------- Tasks ---------------------------------- */
function TasksPanel({ open, setOpen, draft, setDraft }: any) {
  const qc = useQueryClient()
  const toast = useToast().push
  const { data, isLoading } = useQuery({ queryKey: ['tasks'], queryFn: () => get<{ items: any[] }>('/workspace/tasks') })

  const create = useMutation({
    mutationFn: () => post('/workspace/tasks', draft),
    onSuccess: () => { setOpen(false); setDraft({ title: '', priority: 'medium', project: 'Research' }); qc.invalidateQueries({ queryKey: ['tasks'] }); toast('success', 'Task added') },
    onError: (e) => toast('error', 'Failed', apiErrorMessage(e)),
  })
  const toggle = async (id: number, done: boolean) => {
    await put(`/workspace/tasks/${id}?done=${!done}`)
    qc.invalidateQueries({ queryKey: ['tasks'] })
  }
  const remove = useMutation({
    mutationFn: (id: number) => del(`/workspace/tasks/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['tasks'] }),
  })

  const todo = data?.items?.filter((t) => !t.done) || []
  const done = data?.items?.filter((t) => t.done) || []

  return (
    <div>
      <div className="mb-4 flex justify-end">
        <Button icon={<Plus size={15} />} onClick={() => setOpen(true)}>New Task</Button>
      </div>
      {isLoading ? (
        <SkeletonRows rows={4} />
      ) : !data?.items?.length ? (
        <EmptyState icon={<ListTodo size={24} />} title="No tasks" message="Plan your research pipeline — reading, experiments, writing milestones." />
      ) : (
        <div className="space-y-2">
          {todo.map((t: any) => (
            <TaskRow key={t.id} task={t} onToggle={() => toggle(t.id, t.done)} onRemove={() => remove.mutate(t.id)} />
          ))}
          {done.length > 0 && (
            <>
              <div className="pt-2 text-[10px] font-semibold uppercase tracking-wider text-faint">Completed</div>
              {done.map((t: any) => (
                <TaskRow key={t.id} task={t} onToggle={() => toggle(t.id, t.done)} onRemove={() => remove.mutate(t.id)} />
              ))}
            </>
          )}
        </div>
      )}
      <Dialog open={open} onClose={() => setOpen(false)} title="New task">
        <div className="space-y-3">
          <Input placeholder="Task title" value={draft.title} onChange={(e) => setDraft({ ...draft, title: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <select className="h-9.5 rounded-lg border border-line/15 bg-raised/60 px-3 text-sm text-ink" value={draft.priority} onChange={(e) => setDraft({ ...draft, priority: e.target.value })}>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
            <Input placeholder="Project (e.g. Thesis)" value={draft.project} onChange={(e) => setDraft({ ...draft, project: e.target.value })} />
          </div>
          <Button className="w-full" disabled={!draft.title.trim()} onClick={() => create.mutate()} loading={create.isPending}>Add task</Button>
        </div>
      </Dialog>
    </div>
  )
}

function TaskRow({ task, onToggle, onRemove }: { task: any; onToggle: () => void; onRemove: () => void }) {
  return (
    <div className={`flex items-center justify-between rounded-xl border border-line/10 bg-surface/40 p-3 ${task.done ? 'opacity-50' : ''}`}>
      <div className="flex min-w-0 items-center gap-3">
        <input type="checkbox" checked={task.done} onChange={onToggle} className="h-4 w-4 accent-[#6366f1]" />
        <div className="min-w-0">
          <span className={`text-sm ${task.done ? 'line-through text-faint' : 'text-ink'}`}>{task.title}</span>
          <div className="mt-0.5 flex items-center gap-2 text-[10px] text-faint">
            <Badge tone={task.priority === 'high' ? 'bad' : task.priority === 'medium' ? 'warn' : 'neutral'}>{task.priority}</Badge>
            {task.project && <span>{task.project}</span>}
            {task.due && <span>{task.due}</span>}
          </div>
        </div>
      </div>
      <button className="text-faint transition hover:text-bad" onClick={onRemove}><Trash2 size={13} /></button>
    </div>
  )
}

/* ------------------------------ Mind maps -------------------------------- */
function MindMapsPanel({ open, setOpen, draft, setDraft }: any) {
  const qc = useQueryClient()
  const toast = useToast().push
  const { data, isLoading } = useQuery({ queryKey: ['mindmaps'], queryFn: () => get<{ items: any[] }>('/workspace/mindmaps') })
  const [active, setActive] = useState<any>(null)
  const [mmTitle, setMmTitle] = useState('')
  const [nodeLabel, setNodeLabel] = useState('')
  const [selFrom, setSelFrom] = useState<string | null>(null)

  const create = useMutation({
    mutationFn: () => post('/workspace/mindmaps', { title: draft.title, nodes: [{ id: 'n1', label: draft.title || 'Mind map', type: 'concept' }], edges: [] }),
    onSuccess: (res) => {
      setOpen(false)
      setDraft({ title: '' })
      qc.invalidateQueries({ queryKey: ['mindmaps'] })
      toast('success', 'Mind map created')
      setActive(res)
    },
  })

  const update = async (mm: any) => {
    await put(`/workspace/mindmaps/${mm.id}`, { title: mm.title, nodes: mm.nodes, edges: mm.edges })
    qc.invalidateQueries({ queryKey: ['mindmaps'] })
  }

  const addNode = () => {
    if (!active || !nodeLabel.trim()) return
    const id = `n${Date.now()}`
    const next = { ...active, nodes: [...active.nodes, { id, label: nodeLabel, type: 'concept' }] }
    setNodeLabel('')
    setActive(next)
    update(next)
  }

  const connect = (fromId: string | null) => {
    if (!fromId) return
    if (!selFrom) { setSelFrom(fromId); return }
    if (selFrom === fromId) { setSelFrom(null); return }
    const next = { ...active, edges: [...active.edges, { source: selFrom, target: fromId, relation: 'links' }] }
    setSelFrom(null)
    setActive(next)
    update(next)
  }

  const removeNode = (id: string) => {
    if (!active) return
    const next = {
      ...active,
      nodes: active.nodes.filter((n: any) => n.id !== id),
      edges: active.edges.filter((e: any) => e.source !== id && e.target !== id),
    }
    setActive(next)
    update(next)
  }

  const activeGraph = useMemo(() => {
    if (!active) return { nodes: [], edges: [] }
    return {
      nodes: active.nodes.map((n: any): GraphNode => ({ id: n.id, label: n.label, type: 'concept' })),
      edges: active.edges.map((e: any, i: number): GraphEdge => ({ source: e.source, target: e.target, relation: e.relation })),
    }
  }, [active])

  return (
    <div>
      <div className="mb-4 flex justify-end">
        <Button icon={<Plus size={15} />} onClick={() => setOpen(true)}>New Mind Map</Button>
      </div>
      {isLoading ? (
        <SkeletonRows rows={4} />
      ) : !data?.items?.length ? (
        <EmptyState icon={<Brain size={24} />} title="No mind maps" message="Map out research plans, argument structures and related-work trees." />
      ) : (
        <div className="grid gap-3 md:grid-cols-3">
          {data.items.map((m) => (
            <Card key={m.id} hover className="p-4" onClick={() => { setActive(m); setMmTitle(m.title) }}>
              <div className="flex items-center gap-2">
                <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-accent/15 text-accent"><Brain size={16} /></span>
                <div>
                  <div className="text-sm font-semibold text-ink">{m.title}</div>
                  <div className="text-[11px] text-faint">{m.nodes?.length || 0} nodes · {m.edges?.length || 0} links</div>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Dialog open={!!active} onClose={() => setActive(null)} title={active?.title} wide>
        {active && (
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <Input value={mmTitle} onChange={(e) => { setMmTitle(e.target.value); setActive({ ...active, title: e.target.value }) }} className="flex-1" />
              <Input placeholder="New node label…" value={nodeLabel} onChange={(e) => setNodeLabel(e.target.value)} className="flex-1" onKeyDown={(e) => e.key === 'Enter' && addNode()} />
              <Button size="sm" onClick={addNode} icon={<Plus size={13} />}>Add</Button>
              <Button
                size="sm"
                variant={selFrom ? 'primary' : 'secondary'}
                icon={<Link2 size={13} />}
                onClick={() => { if (selFrom) { setSelFrom(null); } else toast('info', 'Select the source node to link from') }}
              >
                {selFrom ? 'Linking…' : 'Link'}
              </Button>
            </div>
            <div className="rounded-xl border border-line/10">
              <CytoscapeGraph
                nodes={activeGraph.nodes}
                edges={activeGraph.edges}
                height={380}
                layout="cose"
                onNodeClick={(n) => {
                  if (selFrom) connect(String(n.id))
                }}
              />
            </div>
            <div className="flex flex-wrap gap-1.5">
              {active.nodes.map((n: any) => (
                <span
                  key={n.id}
                  className={`flex cursor-pointer items-center gap-1.5 rounded-lg border px-2 py-1 text-[11px] transition ${selFrom === n.id ? 'border-accent bg-accent/20 text-accent' : 'border-line/15 bg-raised/50 text-muted hover:border-accent/40'}`}
                  onClick={() => connect(String(n.id))}
                >
                  {n.label}
                  <X size={10} className="text-faint hover:text-bad" onClick={(e) => { e.stopPropagation(); removeNode(n.id) }} />
                </span>
              ))}
            </div>
          </div>
        )}
      </Dialog>

      <Dialog open={open} onClose={() => setOpen(false)} title="New mind map">
        <div className="space-y-3">
          <Input placeholder="Mind map title" value={draft.title} onChange={(e) => setDraft({ ...draft, title: e.target.value })} />
          <Button className="w-full" disabled={!draft.title.trim()} onClick={() => create.mutate()} loading={create.isPending}>Create</Button>
        </div>
      </Dialog>
    </div>
  )
}
