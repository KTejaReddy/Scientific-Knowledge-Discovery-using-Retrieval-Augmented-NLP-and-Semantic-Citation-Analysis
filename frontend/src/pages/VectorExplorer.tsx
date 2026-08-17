import { useQuery, useMutation } from '@tanstack/react-query'
import { Database, HardDrive, Layers, RefreshCw, Gauge, Clock } from 'lucide-react'
import { get, post, apiErrorMessage } from '@/lib/api'
import { PageHeader, Card, CardHeader, Badge, Button, Table, TRow, TCell, SkeletonRows, Progress } from '@/components/ui'
import { StatCard } from '@/components/ui'
import { useToast } from '@/lib/toast'

export default function VectorExplorer() {
  const toast = useToast().push
  const { data, isLoading } = useQuery({ queryKey: ['vector-explorer'], queryFn: () => get<any>('/vector/explorer') })
  const { data: tasks } = useQuery({
    queryKey: ['vector-rebuild-check'],
    queryFn: () => get<any>('/vector/explorer'),
    enabled: false,
  })

  const rebuild = useMutation({
    mutationFn: () => post<{ task_id: number }>('/vector/rebuild', { type: 'rebuild_embeddings' }),
    onSuccess: (res) => toast('info', 'Embedding rebuild queued', `Task #${res.task_id} — re-embeds the entire corpus`),
    onError: (e) => toast('error', 'Rebuild failed', apiErrorMessage(e)),
  })

  return (
    <div>
      <PageHeader
        title="Vector Database Explorer"
        subtitle="Inspect the embedding index, retrieval telemetry and vector health"
        actions={
          <Button variant="secondary" icon={<RefreshCw size={14} />} onClick={() => rebuild.mutate()} loading={rebuild.isPending}>
            Rebuild Index
          </Button>
        }
      />

      <div className="grid grid-cols-2 gap-3 md:grid-cols-4 xl:grid-cols-6">
        <StatCard label="Backend" value={data?.backend || '—'} icon={<Database size={18} />} accent="#6366f1" />
        <StatCard label="Model" value={data?.model || '—'} icon={<Layers size={18} />} accent="#22d3ee" />
        <StatCard label="Dimension" value={data?.dim || '—'} icon={<Layers size={18} />} accent="#a78bfa" />
        <StatCard label="Vectors" value={data?.count?.toLocaleString() || '—'} icon={<HardDrive size={18} />} accent="#4ade80" />
        <StatCard label="Size" value={data ? `${data.size_mb} MB` : '—'} icon={<Database size={18} />} accent="#fb923c" />
        <StatCard label="Avg retrieval" value={data ? `${data.retrieval?.avg_latency_ms ?? '—'}ms` : '—'} icon={<Gauge size={18} />} accent="#f472b6" />
      </div>

      <Card className="mt-4 p-5">
        <CardHeader title="Retrieval telemetry" subtitle="From the search log" />
        {isLoading ? (
          <SkeletonRows rows={2} />
        ) : (
          <div className="grid grid-cols-2 gap-3 md:grid-cols-5">
            {[
              ['Total searches', data?.retrieval?.total_searches],
              ['Average', `${data?.retrieval?.avg_latency_ms ?? '—'}ms`],
              ['p50', `${data?.retrieval?.p50_ms ?? '—'}ms`],
              ['p95', `${data?.retrieval?.p95_ms ?? '—'}ms`],
              ['Indexed papers', data?.indexed_papers],
            ].map(([label, value]) => (
              <div key={label as string} className="rounded-xl bg-line/5 p-3 text-center">
                <div className="font-mono text-xl font-bold text-ink">{value ?? '—'}</div>
                <div className="mt-0.5 flex items-center justify-center gap-1 text-[10px] uppercase tracking-wider text-faint"><Clock size={10} /> {label}</div>
              </div>
            ))}
          </div>
        )}
      </Card>

      <Card className="mt-4 overflow-hidden">
        <CardHeader title="Embedding records" subtitle="Latest indexed vectors" className="px-5 pt-5" />
        <Table headers={['Paper ID', 'Model', 'Dimension', 'Status', 'Created']}>
          {data?.samples?.map((s: any) => (
            <TRow key={s.paper_id}>
              <TCell><span className="font-mono text-accent">#{s.paper_id}</span></TCell>
              <TCell className="text-muted">{s.model}</TCell>
              <TCell className="font-mono">{s.dim}</TCell>
              <TCell><Badge tone="good">{s.status}</Badge></TCell>
              <TCell className="text-faint">{s.created_at?.slice(0, 19).replace('T', ' ')}</TCell>
            </TRow>
          ))}
        </Table>
      </Card>
    </div>
  )
}
