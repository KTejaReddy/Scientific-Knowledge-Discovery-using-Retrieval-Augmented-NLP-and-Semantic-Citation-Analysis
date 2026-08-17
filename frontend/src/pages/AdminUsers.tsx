import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { UserCog, Search, ShieldCheck } from 'lucide-react'
import { get, put, apiErrorMessage } from '@/lib/api'
import type { Paginated, User } from '@/lib/types'
import { PageHeader, Card, Input, Select, Badge, Table, TRow, TCell, SkeletonRows, Pagination, Avatar, EmptyState } from '@/components/ui'
import { useToast } from '@/lib/toast'

export default function AdminUsers() {
  const toast = useToast().push
  const qc = useQueryClient()
  const [page, setPage] = useState(1)
  const [q, setQ] = useState('')
  const [roleFilter, setRoleFilter] = useState('')

  const { data, isLoading } = useQuery({
    queryKey: ['admin-users', page, q, roleFilter],
    queryFn: () => get<Paginated<User> & { roles: { key: string; label: string; limit: number }[] }>('/admin/users', { page, page_size: 20, q: q || undefined, role: roleFilter || undefined }),
  })

  const setRole = useMutation({
    mutationFn: ({ id, role }: { id: number; role: string }) => put(`/admin/users/${id}/role?role=${role}`),
    onSuccess: () => {
      toast('success', 'Role updated')
      qc.invalidateQueries({ queryKey: ['admin-users'] })
    },
    onError: (e) => toast('error', 'Failed', apiErrorMessage(e)),
  })

  const setActive = useMutation({
    mutationFn: ({ id, active }: { id: number; active: boolean }) => put(`/admin/users/${id}/active?active=${active}`),
    onSuccess: () => {
      toast('success', 'Account status updated')
      qc.invalidateQueries({ queryKey: ['admin-users'] })
    },
    onError: (e) => toast('error', 'Failed', apiErrorMessage(e)),
  })

  return (
    <div>
      <PageHeader
        title="User Administration"
        subtitle="Manage roles, permissions and account status — changes are audit-logged"
        actions={<Badge tone="accent"><ShieldCheck size={11} /> Admin only</Badge>}
      />
      <div className="mb-4 flex flex-wrap gap-2">
        <div className="relative w-64">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-faint" />
          <Input value={q} onChange={(e) => { setQ(e.target.value); setPage(1) }} placeholder="Search users…" className="pl-9" />
        </div>
        <Select value={roleFilter} onChange={(e) => { setRoleFilter(e.target.value); setPage(1) }} className="w-40">
          <option value="">All roles</option>
          {data?.roles?.map((r) => <option key={r.key} value={r.key}>{r.label}</option>)}
        </Select>
      </div>

      <Card className="overflow-hidden">
        {isLoading ? (
          <div className="p-4"><SkeletonRows rows={8} /></div>
        ) : !data?.items?.length ? (
          <EmptyState icon={<UserCog size={24} />} title="No users found" />
        ) : (
          <Table headers={['User', 'Email', 'Role', 'AI limit', 'Status', 'Joined']}>
            {data.items.map((u) => (
              <TRow key={u.id}>
                <TCell>
                  <div className="flex items-center gap-2.5">
                    <Avatar name={u.full_name} size={30} />
                    <span className="font-medium text-ink">{u.full_name}</span>
                  </div>
                </TCell>
                <TCell className="text-muted">{u.email}</TCell>
                <TCell>
                  <Select value={u.role} onChange={(e) => setRole.mutate({ id: u.id, role: e.target.value })} className="h-8 w-36 text-xs">
                    {data.roles.map((r) => <option key={r.key} value={r.key}>{r.label}</option>)}
                  </Select>
                </TCell>
                <TCell className="font-mono">{u.ai_limits?.requests_per_minute ?? '—'}/min</TCell>
                <TCell>
                  <button onClick={() => setActive.mutate({ id: u.id, active: !u.is_active })}>
                    <Badge tone={u.is_active ? 'good' : 'bad'}>{u.is_active ? 'Active' : 'Disabled'}</Badge>
                  </button>
                </TCell>
                <TCell className="font-mono text-[11px] text-faint">{u.created_at?.slice(0, 10)}</TCell>
              </TRow>
            ))}
          </Table>
        )}
        {data && <div className="px-4 pb-3"><Pagination page={data.page} pages={data.pages} onPage={setPage} total={data.total} /></div>}
      </Card>

      <div className="mt-4 grid gap-3 md:grid-cols-3">
        {data?.roles?.map((r) => (
          <Card key={r.key} className="p-4">
            <div className="flex items-center justify-between">
              <span className="text-sm font-semibold text-ink">{r.label}</span>
              <Badge tone="accent">{r.limit}/min</Badge>
            </div>
            <p className="mt-1.5 text-[11px] text-faint">
              {r.key === 'admin' ? 'Full access, all modules, no module restrictions.' :
               r.key === 'researcher' ? 'Full research modules + AI workspace + uploads.' :
               r.key === 'professor' ? 'Same as researcher with elevated AI limits.' :
               r.key === 'reviewer' ? 'Read + analysis modules, no content uploads.' :
               r.key === 'student' ? 'Core research modules, moderate AI limits.' :
               'Read-only access, lowest AI limits.'}
            </p>
          </Card>
        ))}
      </div>
    </div>
  )
}
