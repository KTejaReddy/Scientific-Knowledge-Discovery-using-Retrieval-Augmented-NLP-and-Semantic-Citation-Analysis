import { useQuery } from '@tanstack/react-query'
import { Highlighter, Trash2 } from 'lucide-react'
import { get, del } from '@/lib/api'
import { PageHeader, Card, Badge, SkeletonRows, EmptyState, Button } from '@/components/ui'
import { useToast } from '@/lib/toast'

const COLORS: Record<string, string> = {
  '#f59e0b': 'Amber',
  '#22d3ee': 'Cyan',
  '#4ade80': 'Green',
  '#f472b6': 'Pink',
  '#a78bfa': 'Violet',
}

export default function Annotations() {
  const toast = useToast().push
  const { data, isLoading, refetch } = useQuery({ queryKey: ['annotations'], queryFn: () => get<{ items: any[] }>('/workspace/annotations') })

  const remove = async (id: number) => {
    try {
      await del(`/workspace/annotations/${id}`)
      toast('info', 'Annotation removed')
      refetch()
    } catch {
      toast('error', 'Failed to remove')
    }
  }

  return (
    <div>
      <PageHeader title="Annotations" subtitle="Quotes and notes you highlighted across the corpus" />
      {isLoading ? (
        <SkeletonRows rows={5} />
      ) : !data?.items?.length ? (
        <EmptyState
          icon={<Highlighter size={24} />}
          title="No annotations yet"
          message="Highlight passages in papers and attach notes to build your reading trail."
        />
      ) : (
        <div className="grid gap-3 md:grid-cols-2">
          {data.items.map((a) => (
            <Card key={a.id} hover className="p-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="h-3 w-3 rounded-full" style={{ background: a.color }} />
                  <Badge tone="neutral">{COLORS[a.color] || a.color}</Badge>
                </div>
                <button className="text-faint transition hover:text-bad" onClick={() => remove(a.id)}><Trash2 size={14} /></button>
              </div>
              <blockquote className="mt-3 border-l-2 pl-3 text-xs italic leading-relaxed text-slate-400" style={{ borderColor: a.color }}>
                “{a.quote}”
              </blockquote>
              {a.note && <p className="mt-2 text-xs text-muted">{a.note}</p>}
              <div className="mt-3 flex items-center justify-between border-t border-line/10 pt-2">
                <span className="truncate text-[11px] text-faint">{a.paper?.title}</span>
                <Button size="sm" variant="ghost" onClick={() => window.open(`/papers?id=${a.paper_id}`, '_blank')}>Open paper</Button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
