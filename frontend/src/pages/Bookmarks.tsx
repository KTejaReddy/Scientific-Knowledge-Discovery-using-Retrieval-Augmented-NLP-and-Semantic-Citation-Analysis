import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Bookmark, GitFork } from 'lucide-react'
import { get, del } from '@/lib/api'
import { PageHeader, Card, Badge, SkeletonRows, EmptyState, Button } from '@/components/ui'
import { useToast } from '@/lib/toast'

export default function Bookmarks() {
  const toast = useToast().push
  const { data, isLoading, refetch } = useQuery({ queryKey: ['bookmarks'], queryFn: () => get<{ items: any[] }>('/workspace/bookmarks') })

  const remove = async (paperId: number) => {
    try {
      await del(`/workspace/bookmarks/${paperId}`)
      toast('info', 'Bookmark removed')
      refetch()
    } catch {
      toast('error', 'Failed to remove')
    }
  }

  return (
    <div>
      <PageHeader title="Bookmarks" subtitle="Papers you saved for later reading" />
      {isLoading ? (
        <SkeletonRows rows={5} />
      ) : !data?.items?.length ? (
        <EmptyState
          icon={<Bookmark size={24} />}
          title="No bookmarks yet"
          message="Hit the bookmark icon on any search result or paper to save it here."
          action={<Link to="/search"><Button>Find papers to bookmark</Button></Link>}
        />
      ) : (
        <div className="grid gap-3">
          {data.items.map((b) => (
            <Card key={b.id} hover className="p-4">
              <div className="flex items-start justify-between gap-4">
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <Badge tone="warn"><Bookmark size={10} /> Saved</Badge>
                    <Badge tone="neutral">{b.paper.topic || 'General'}</Badge>
                  </div>
                  <Link to={`/papers?id=${b.paper.id}`} className="mt-1.5 block text-sm font-semibold text-ink hover:text-accent">{b.paper.title}</Link>
                  <div className="mt-1 text-[11px] text-faint">
                    {b.paper.authors?.slice(0, 3).map((a: any) => a.name).join(', ')} · {b.paper.year}
                  </div>
                  <p className="mt-2 line-clamp-2 text-xs text-muted">{b.paper.summary}</p>
                </div>
                <div className="flex shrink-0 flex-col items-end gap-2">
                  <span className="flex items-center gap-1 font-mono text-xs text-accent"><GitFork size={12} /> {b.paper.citation_count}</span>
                  <Button size="sm" variant="ghost" onClick={() => remove(b.paper_id)}>Remove</Button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
