import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { ShieldCheck, Search } from 'lucide-react'
import { get } from '@/lib/api'
import type { Paginated } from '@/lib/types'
import { PageHeader, Card, Input, Badge, Table, TRow, TCell, SkeletonRows, Pagination, EmptyState, CopyButton } from '@/components/ui'

const ACTION_TONES: Record<string, 'accent' | 'good' | 'warn' | 'bad' | 'info' | 'neutral'> = {
  'auth.login': 'info',
  'auth.register': 'info',
  'papers.create': 'accent',
  'papers.upload': 'accent',
  'papers.update': 'warn',
  'papers.delete': 'bad',
  'admin.set_role': 'warn',
  'admin.set_active': 'warn',
  'integrations.save': 'info',
}

export default function AuditLogs() {
  const [page, setPage] = useState(1)
  const [action, setAction] = useState('')
  const [q, setQ] = useState('')

  const { data, isLoading } = useQuery({
    queryKey: ['audit', page, action, q],
    queryFn: () => get<Paginated<any>>('/admin/audit-logs', { page, page_size: 25, action: action || undefined, user_id: q ? Number(q) : undefined }),
  })

  return (
    <div>
      <PageHeader
        title="Audit Logs"
        subtitle="Every security-sensitive action across the platform — immutable record"
        actions={<Badge tone="accent"><ShieldCheck size={11} /> {data?.total?.toLocaleString() || '—'} entries</Badge>}
      />
      <div className="mb-4 flex flex-wrap gap-2">
        <div className="relative w-56">
          <Search size={13} className="absolute left-3 top-1/2 -translate-y-1/2 text-faint" />
          <Input placeholder="Filter by user ID…" value={q} onChange={(e) => { setQ(e.target.value); setPage(1) }} className="pl-8" />
        </div>
        <Input placeholder="Filter by action (e.g. papers.upload)…" value={action} onChange={(e) => { setAction(e.target.value); setPage(1) }} className="w-64" />
      </div>

      <Card className="overflow-hidden">
        {isLoading ? (
          <div className="p-4"><SkeletonRows rows={8} /></div>
        ) : !data?.items?.length ? (
          <EmptyState icon={<ShieldCheck size={24} />} title="No audit entries" message="Actions like logins, paper changes and role updates will appear here." />
        ) : (
          <Table headers={['Time', 'User', 'Action', 'Resource', 'Details', 'IP']}>
            {data.items.map((log) => (
              <TRow key={log.id}>
                <TCell className="font-mono text-[11px] text-faint">{log.created_at?.slice(0, 19).replace('T', ' ')}</TCell>
                <TCell><span className="font-mono">#{log.user_id ?? '—'}</span></TCell>
                <TCell><Badge tone={ACTION_TONES[log.action] || 'neutral'}>{log.action}</Badge></TCell>
                <TCell className="text-muted">{log.resource} {log.resource_id && <span className="font-mono text-faint">#{log.resource_id}</span>}</TCell>
                <TCell className="max-w-[220px]">
                  <div className="flex items-center gap-1.5">
                    <span className="truncate font-mono text-[11px] text-faint">{JSON.stringify(log.details)?.slice(0, 60)}</span>
                    <CopyButton text={JSON.stringify(log.details)} />
                  </div>
                </TCell>
                <TCell className="font-mono text-[11px] text-faint">{log.ip || '—'}</TCell>
              </TRow>
            ))}
          </Table>
        )}
        {data && <div className="px-4 pb-3"><Pagination page={data.page} pages={data.pages} onPage={setPage} total={data.total} /></div>}
      </Card>
    </div>
  )
}
