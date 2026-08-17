import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { User as UserIcon, KeyRound, Gauge, Copy, Check } from 'lucide-react'
import { get, post, apiErrorMessage } from '@/lib/api'
import { useAuth } from '@/lib/auth'
import { PageHeader, Card, CardHeader, Button, Input, Field, Badge, SkeletonRows, CopyButton } from '@/components/ui'
import { useToast } from '@/lib/toast'

export default function Settings() {
  const { user, token, refresh } = useAuth()
  const toast = useToast().push
  const [copied, setCopied] = useState(false)
  const [pw, setPw] = useState({ current: '', next: '' })

  const { data: me } = useQuery({ queryKey: ['me'], queryFn: () => get<any>('/auth/me') })
  const { data: roles } = useQuery({ queryKey: ['roles'], queryFn: () => get<any>('/auth/roles') })

  const changePw = useMutation({
    mutationFn: () => post('/auth/change-password', { current_password: pw.current, new_password: pw.next }),
    onSuccess: () => {
      toast('success', 'Password updated')
      setPw({ current: '', next: '' })
    },
    onError: (e) => toast('error', 'Password change failed', apiErrorMessage(e)),
  })

  return (
    <div>
      <PageHeader title="Settings" subtitle="Your profile, security and AI usage limits" />
      <div className="grid gap-4 lg:grid-cols-2">
        <Card className="p-5">
          <CardHeader title="Profile" subtitle={`Role: ${me?.role_display || user?.role_display}`} />
          <div className="space-y-4">
            <Field label="Full name"><Input value={me?.full_name || ''} readOnly /></Field>
            <Field label="Email"><Input value={me?.email || ''} readOnly /></Field>
            <Field label="Institution"><Input value={me?.institution || '—'} readOnly /></Field>
            <Field label="ORCID"><Input value={me?.orcid || '—'} readOnly /></Field>
            <div className="flex items-center gap-2 rounded-xl bg-line/5 px-3 py-2.5">
              <Badge tone="accent">{me?.role_display || user?.role_display}</Badge>
              <span className="text-xs text-faint">Role permissions are enforced server-side</span>
            </div>
          </div>
        </Card>

        <div className="space-y-4">
          <Card className="p-5">
            <CardHeader title="Security" subtitle="Rotate your password" />
            <div className="space-y-4">
              <Field label="Current password"><Input type="password" value={pw.current} onChange={(e) => setPw({ ...pw, current: e.target.value })} /></Field>
              <Field label="New password"><Input type="password" value={pw.next} onChange={(e) => setPw({ ...pw, next: e.target.value })} /></Field>
              <Button disabled={pw.current.length < 6 || pw.next.length < 6} onClick={() => changePw.mutate()} loading={changePw.isPending} icon={<KeyRound size={14} />}>
                Update password
              </Button>
            </div>
          </Card>

          <Card className="p-5">
            <CardHeader title="AI usage limits" subtitle={`Your role allows ${me?.limits ?? '—'} requests per minute`} />
            <div className="space-y-2">
              {roles?.map((r: any) => (
                <div key={r.key} className="flex items-center justify-between rounded-lg bg-line/5 px-3 py-2 text-xs">
                  <span className={r.key === me?.role ? 'font-semibold text-accent' : 'text-muted'}>{r.label}</span>
                  <span className="font-mono text-faint">{r.limit}/min</span>
                </div>
              ))}
            </div>
          </Card>

          <Card className="p-5">
            <CardHeader title="API token" subtitle="Use with the REST API — it is valid for 7 days" />
            <div className="flex items-center gap-2">
              <code className="min-w-0 flex-1 truncate rounded-lg bg-black/40 px-3 py-2 font-mono text-[11px] text-emerald-300">{token || '—'}</code>
              <Button
                size="sm"
                variant="secondary"
                onClick={() => {
                  if (!token) return
                  navigator.clipboard.writeText(token)
                  setCopied(true)
                  setTimeout(() => setCopied(false), 1300)
                }}
              >
                {copied ? <Check size={13} className="text-good" /> : <Copy size={13} />}
              </Button>
            </div>
          </Card>
        </div>
      </div>
    </div>
  )
}
