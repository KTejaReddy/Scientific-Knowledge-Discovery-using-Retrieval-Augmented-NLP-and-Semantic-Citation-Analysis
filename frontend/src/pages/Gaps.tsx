import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { Lightbulb, Play, Download, Sparkles } from 'lucide-react'
import { get, post, apiErrorMessage } from '@/lib/api'
import { PageHeader, Card, CardHeader, Badge, Button, SkeletonRows, Dialog, Progress, EmptyState } from '@/components/ui'
import { useToast } from '@/lib/toast'

export default function Gaps() {
  const toast = useToast().push
  const [taskId, setTaskId] = useState<number | null>(null)
  const [idea, setIdea] = useState<string | null>(null)

  const { data, isLoading, refetch } = useQuery({ queryKey: ['gaps'], queryFn: () => get<any>('/gaps') })
  const { data: task } = useQuery({
    queryKey: ['task', taskId],
    queryFn: () => get<any>(`/tasks/${taskId}`),
    enabled: !!taskId,
    refetchInterval: (q) => (q.state.data?.status === 'completed' || q.state.data?.status === 'failed' ? false : 1200),
  })

  const analyze = useMutation({
    mutationFn: () => post<{ task_id: number }>('/gaps/analyze', { type: 'gap_analysis', payload: {} }),
    onSuccess: (res) => {
      setTaskId(res.task_id)
      toast('info', 'Gap analysis started', `Task #${res.task_id} scans all 100 topics for under-explored combinations`)
    },
    onError: (e) => toast('error', 'Failed to start', apiErrorMessage(e)),
  })

  const exportReport = async () => {
    const token = localStorage.getItem('scilens_token')
    const resp = await fetch('/api/v1/gaps/report', { headers: { Authorization: `Bearer ${token}` } })
    const data = await resp.json()
    const blob = new Blob([data.markdown], { type: 'text/markdown' })
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = 'research-gap-report.md'
    a.click()
  }

  if (task?.status === 'completed') {
    setTaskId(null)
    refetch()
  }

  const summary = data?.summary
  const gaps = data?.items || []

  return (
    <div>
      <PageHeader
        title="Research Gap Analysis"
        subtitle="Automatically mined under-explored combinations, missing comparisons and open challenges"
        actions={
          <>
            <Button variant="secondary" icon={<Download size={14} />} onClick={exportReport}>Export Report</Button>
            <Button icon={<Play size={14} />} onClick={() => analyze.mutate()} loading={analyze.isPending}>Run Analysis</Button>
          </>
        }
      />

      {task && task.status === 'running' && (
        <Card className="mb-4 p-4"><Progress value={task.progress} label={`Task #${task.id} — ${task.message || 'analyzing'} `} /></Card>
      )}

      {/* Summary strip */}
      <div className="mb-5 grid grid-cols-2 gap-3 md:grid-cols-4">
        <SummaryCard label="Total gaps" value={summary?.total ?? '—'} color="#6366f1" />
        <SummaryCard label="Under-explored" value={summary?.by_kind?.under_explored ?? '—'} color="#22d3ee" />
        <SummaryCard label="Missing comparisons" value={summary?.by_kind?.missing_comparison ?? '—'} color="#f472b6" />
        <SummaryCard label="High severity" value={summary?.by_severity?.high ?? '—'} color="#f87171" />
      </div>

      {isLoading ? (
        <SkeletonRows rows={6} />
      ) : !gaps.length ? (
        <EmptyState icon={<Lightbulb size={24} />} title="No gaps detected yet" message="Run the analysis to mine the corpus for research opportunities." />
      ) : (
        <div className="grid gap-3">
          {gaps.map((g: any, i: number) => (
            <Card key={g.id ?? i} hover className="p-4">
              <div className="flex items-start justify-between gap-4">
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge tone={g.severity === 'high' ? 'bad' : g.severity === 'medium' ? 'warn' : 'neutral'}>{g.severity.toUpperCase()}</Badge>
                    <Badge tone="accent">{g.kind.replace('_', ' ')}</Badge>
                    <Badge tone="info">{g.topic_name}</Badge>
                  </div>
                  <h3 className="mt-2 text-sm font-semibold leading-snug text-ink">{g.title}</h3>
                  <p className="mt-1.5 text-xs leading-relaxed text-muted">{g.description}</p>
                  {(g.opportunities?.length > 0) && (
                    <div className="mt-3">
                      <div className="mb-1.5 flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-faint">
                        <Sparkles size={11} /> Suggested directions
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        {g.opportunities.map((o: string, oi: number) => (
                          <button
                            key={oi}
                            onClick={() => setIdea(o)}
                            className="rounded-lg border border-line/10 bg-line/5 px-2.5 py-1.5 text-left text-[11px] text-muted transition hover:border-accent/40 hover:text-accent"
                          >
                            💡 {o.slice(0, 96)}…
                          </button>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
                <div className="shrink-0 text-right">
                  <div className="font-mono text-lg font-bold text-accent">{g.evidence_count}</div>
                  <div className="text-[10px] text-faint">evidence signals</div>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Dialog open={!!idea} onClose={() => setIdea(null)} title="Novel idea suggestion">
        <div className="rounded-xl border border-accent/25 bg-accent/10 p-4">
          <div className="flex items-center gap-2 text-xs font-semibold text-accent"><Lightbulb size={14} /> Idea</div>
          <p className="mt-2 text-sm leading-relaxed text-ink">{idea}</p>
        </div>
        <p className="mt-3 text-xs leading-relaxed text-faint">
          Validate the idea by running a semantic search for related work — a low-competition slot
          means fewer baselines to beat and a clear novelty claim for your thesis or paper.
        </p>
        <div className="mt-4 flex justify-end">
          <Button variant="secondary" onClick={() => setIdea(null)}>Close</Button>
        </div>
      </Dialog>
    </div>
  )
}

function SummaryCard({ label, value, color }: { label: string; value: number | string; color: string }) {
  return (
    <Card className="p-4">
      <div className="font-mono text-3xl font-bold" style={{ color }}>{value}</div>
      <div className="mt-1 text-xs text-faint">{label}</div>
    </Card>
  )
}
