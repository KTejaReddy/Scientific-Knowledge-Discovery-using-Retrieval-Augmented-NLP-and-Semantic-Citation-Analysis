import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Bookmark, FolderOpen } from 'lucide-react'
import { get } from '@/lib/api'
import type { Paper } from '@/lib/types'
import { PageHeader, Card, Badge, SkeletonRows, EmptyState, Button, ScoreBar } from '@/components/ui'
import { useToast } from '@/lib/toast'
import { del, post } from '@/lib/api'

export default function Library() {
  const toast = useToast().push
  const { data, isLoading, refetch } = useQuery({
    queryKey: ['library'],
    queryFn: () => get<{ items: (Paper & { bookmarked: boolean; collection?: string })[] }>('/workspace/library'),
  })

  const toggleBookmark = async (paperId: number, bookmarked: boolean) => {
    try {
      if (bookmarked) {
        await del(`/workspace/bookmarks/${paperId}`)
        toast('info', 'Removed from bookmarks')
      } else {
        await post(`/workspace/bookmarks?paper_id=${paperId}`)
        toast('success', 'Bookmarked')
      }
      refetch()
    } catch {
      toast('error', 'Action failed')
    }
  }

  return (
    <div>
      <PageHeader
        title="Research Library"
        subtitle="Your bookmarked and collected papers, unified in one workspace"
        actions={
          <>
            <Link to="/collections"><Button variant="secondary" icon={<FolderOpen size={14} />}>Collections</Button></Link>
            <Link to="/bookmarks"><Button variant="secondary" icon={<Bookmark size={14} />}>Bookmarks</Button></Link>
          </>
        }
      />
      {isLoading ? (
        <SkeletonRows rows={6} />
      ) : !data?.items.length ? (
        <EmptyState
          icon={<Bookmark size={24} />}
          title="Your library is empty"
          message="Bookmark papers from search results or add them to collections to build your personal research library."
          action={<Link to="/search"><Button>Explore Semantic Search</Button></Link>}
        />
      ) : (
        <div className="grid gap-3">
          {data.items.map((p) => (
            <Card key={p.id} hover className="p-4">
              <div className="flex items-start justify-between gap-4">
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    {p.collection && <Badge tone="accent"><FolderOpen size={10} /> {p.collection}</Badge>}
                    <Badge tone="neutral">{p.topic || 'General'}</Badge>
                    <Badge tone={p.bookmarked ? 'warn' : 'neutral'}><Bookmark size={10} /> {p.bookmarked ? 'Bookmarked' : 'In library'}</Badge>
                  </div>
                  <Link to={`/papers?id=${p.id}`} className="mt-1.5 block text-sm font-semibold text-ink hover:text-accent">{p.title}</Link>
                  <div className="mt-1 text-[11px] text-faint">
                    {p.authors.slice(0, 3).map((a) => a.name).join(', ')}{p.authors.length > 3 ? ' et al.' : ''} · {p.year} · {p.journal || p.conference || '—'}
                  </div>
                  <p className="mt-2 line-clamp-2 text-xs leading-relaxed text-muted">{p.summary}</p>
                </div>
                <div className="flex shrink-0 flex-col items-end gap-2">
                  {typeof p.similarity === 'number' && <ScoreBar value={p.similarity} />}
                  <span className="font-mono text-xs text-accent">{p.citation_count} cites</span>
                  <Button size="sm" variant="ghost" onClick={() => toggleBookmark(p.id, p.bookmarked)}>
                    {p.bookmarked ? 'Remove' : 'Bookmark'}
                  </Button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
