import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { Layers, TrendingUp, TrendingDown, Play, Loader2, Hash } from 'lucide-react'
import { get, post, apiErrorMessage } from '@/lib/api'
import type { Topic } from '@/lib/types'
import { PageHeader, Card, CardHeader, Badge, SkeletonRows, Button, Dialog, Select, Progress, EmptyState } from '@/components/ui'
import { Donut, Bars } from '@/components/charts'
import { useToast } from '@/lib/toast'

export default function Topics() {
  const toast = useToast().push
  const [runOpen, setRunOpen] = useState(false)
  const [nTopics, setNTopics] = useState(12)
  const [taskId, setTaskId] = useState<number | null>(null)

  const { data, isLoading } = useQuery({ queryKey: ['topics'], queryFn: () => get<{ items: Topic[] }>('/topics') })
  const { data: evolution } = useQuery({ queryKey: ['topics-evolution'], queryFn: () => get<{ items: any[] }>('/topics/evolution') })

  const runModel = useMutation({
    mutationFn: () => post<{ task_id: number }>('/topics/run-model', { type: 'topic_model', payload: { n_topics: nTopics } }),
    onSuccess: (res) => {
      setTaskId(res.task_id)
      setRunOpen(false)
      toast('info', 'Unsupervised topic model started', `Task #${res.task_id} — BERTopic → LDA → KMeans fallback chain`)
    },
    onError: (e) => toast('error', 'Failed to start', apiErrorMessage(e)),
  })

  const { data: task } = useQuery({
    queryKey: ['task', taskId],
    queryFn: () => get<any>(`/tasks/${taskId}`),
    enabled: !!taskId,
    refetchInterval: (q) => (q.state.data?.status === 'completed' || q.state.data?.status === 'failed' ? false : 1500),
  })

  const topics = data?.items || []

  return (
    <div>
      <PageHeader
        title="Topic Modeling"
        subtitle="100 curated research topics with evolution signals — plus unsupervised discovery on demand"
        actions={
          <Button icon={<Play size={14} />} onClick={() => setRunOpen(true)}>Run Discovery Model</Button>
        }
      />

      {task && task.status === 'running' && (
        <Card className="mb-4 p-4">
          <Progress value={task.progress} label={`Task #${task.id} — ${task.message || 'running'}`} />
        </Card>
      )}
      {task && task.status === 'completed' && (
        <Card className="mb-4 border-good/30 p-4">
          <div className="flex items-center justify-between">
            <div className="text-sm text-ink">
              <Badge tone="good" className="mr-2">Model: {task.result?.model}</Badge>
              {task.result?.topics?.length} topics discovered over {task.result?.n_topics} components
            </div>
            <Button size="sm" variant="secondary" onClick={() => setTaskId(null)}>Dismiss</Button>
          </div>
        </Card>
      )}

      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="p-5 lg:col-span-2">
          <CardHeader title="Topic Distribution" subtitle="Papers per curated topic" />
          {isLoading ? <SkeletonRows rows={4} /> : <Donut data={topics.slice(0, 10).map((t) => ({ name: t.name, value: t.paper_count }))} height={280} />}
        </Card>
        <Card className="p-5">
          <CardHeader title="Emerging Signals" subtitle="Fastest-growing topics" />
          {!topics.length ? <SkeletonRows rows={4} /> : (
            <div className="space-y-2">
              {topics.filter((t) => t.is_emerging).slice(0, 6).map((t) => (
                <div key={t.id} className="flex items-center justify-between rounded-xl bg-line/5 px-3 py-2.5">
                  <div className="flex items-center gap-2 text-xs text-ink">
                    <span className="h-2.5 w-2.5 rounded-full" style={{ background: t.color }} />
                    <span className="max-w-[180px] truncate">{t.name}</span>
                  </div>
                  <Badge tone="good"><TrendingUp size={10} /> {(t.growth_rate * 100).toFixed(0)}%</Badge>
                </div>
              ))}
              {!topics.some((t) => t.is_emerging) && <EmptyState icon={<TrendingUp size={20} />} title="No emerging flags yet" message="Emerging = ≥5 recent papers and >40% growth." />}
            </div>
          )}
        </Card>
      </div>

      <Card className="mt-4 p-5">
        <CardHeader title="Topic Cards" subtitle="Keywords, momentum and representative papers" />
        {isLoading ? (
          <SkeletonRows rows={5} />
        ) : (
          <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
            {topics.map((t) => (
              <div key={t.id} className="rounded-xl border border-line/10 bg-surface/40 p-4 transition hover:border-accent/30">
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="h-3 w-3 shrink-0 rounded-full" style={{ background: t.color }} />
                    <span className="text-sm font-semibold text-ink">{t.name}</span>
                  </div>
                  <div className="flex shrink-0 gap-1">
                    {t.is_emerging && <Badge tone="good"><TrendingUp size={9} /></Badge>}
                    {!t.is_emerging && t.growth_rate < -0.3 && <Badge tone="bad"><TrendingDown size={9} /></Badge>}
                  </div>
                </div>
                <div className="mt-2 flex flex-wrap gap-1">
                  {t.keywords.slice(0, 5).map((k) => (
                    <span key={k} className="flex items-center gap-1 rounded-md bg-raised px-1.5 py-0.5 text-[10px] text-muted"><Hash size={8} /> {k}</span>
                  ))}
                </div>
                <div className="mt-3 flex items-center justify-between text-[11px] text-faint">
                  <span>{t.paper_count} papers · avg {t.avg_year}</span>
                  <span className="font-mono text-accent">{t.area}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>

      <Card className="mt-4 p-5">
        <CardHeader title="Topic Evolution Timeline" subtitle="Papers per year across the top topics" />
        {!evolution?.items?.length ? <SkeletonRows rows={3} /> : <EvolutionHeat items={evolution.items} />}
      </Card>

      <Dialog open={runOpen} onClose={() => setRunOpen(false)} title="Run Unsupervised Topic Discovery">
        <p className="mb-4 text-xs leading-relaxed text-muted">
          Runs BERTopic when installed, otherwise LDA, otherwise TF-IDF + KMeans — over the 2,500 most-cited
          papers. Results stream back through the background task system.
        </p>
        <div className="flex items-center gap-3">
          <Select value={String(nTopics)} onChange={(e) => setNTopics(Number(e.target.value))} className="w-32">
            {[8, 10, 12, 15, 20].map((n) => <option key={n} value={n}>{n} topics</option>)}
          </Select>
          <Button onClick={() => runModel.mutate()} loading={runModel.isPending} icon={<Loader2 size={14} />}>Start</Button>
        </div>
      </Dialog>
    </div>
  )
}

function EvolutionHeat({ items }: { items: { year: number; counts: Record<string, number> }[] }) {
  // Aggregate top-6 topics across years into a compact stacked table
  const topicTotals: Record<string, number> = {}
  items.forEach((y) => Object.entries(y.counts || {}).forEach(([name, c]) => { topicTotals[name] = (topicTotals[name] || 0) + c }))
  const top = Object.entries(topicTotals).sort((a, b) => b[1] - a[1]).slice(0, 6).map(([n]) => n)
  const max = Math.max(1, ...top.map((n) => Math.max(...items.map((y) => y.counts[n] || 0))))
  return (
    <div className="space-y-2">
      {top.map((name) => (
        <div key={name} className="flex items-center gap-3 text-xs">
          <span className="w-48 truncate text-right text-muted">{name}</span>
          <div className="flex flex-1 gap-0.5">
            {items.map((y) => {
              const v = y.counts[name] || 0
              return <div key={y.year} className="h-6 flex-1 rounded-sm" style={{ background: `rgb(99 102 241 / ${0.08 + 0.85 * (v / max)})` }} title={`${y.year}: ${v}`} />
            })}
          </div>
        </div>
      ))}
      <div className="flex items-center gap-3 pt-1 text-[10px] text-faint">
        <span className="w-48" />
        {items.map((y) => <span key={y.year} className="flex-1 text-center">{y.year}</span>)}
      </div>
    </div>
  )
}
