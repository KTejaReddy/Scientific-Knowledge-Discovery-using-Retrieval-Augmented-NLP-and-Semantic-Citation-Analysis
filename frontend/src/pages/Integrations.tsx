import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plug, Key, FlaskConical, ExternalLink, Check, X, Activity } from 'lucide-react'
import { get, post, apiErrorMessage } from '@/lib/api'
import type { Integration } from '@/lib/types'
import { PageHeader, Card, CardHeader, Badge, Button, Input, Dialog, Switch, SkeletonRows, Tabs, EmptyState } from '@/components/ui'
import { useToast } from '@/lib/toast'

const CATEGORY_LABELS: Record<string, string> = {
  llm: 'LLM Providers',
  literature: 'Literature APIs',
  reference: 'Reference Managers',
  developer: 'Developer',
}

export default function Integrations() {
  const toast = useToast().push
  const qc = useQueryClient()
  const [tab, setTab] = useState('all')
  const [configuring, setConfiguring] = useState<Integration | null>(null)
  const [apiKey, setApiKey] = useState('')
  const [baseUrl, setBaseUrl] = useState('')
  const [testing, setTesting] = useState<{ ok: boolean; message: string; latency_ms: number } | null>(null)
  const [testLoading, setTestLoading] = useState(false)

  const { data, isLoading } = useQuery({ queryKey: ['integrations'], queryFn: () => get<{ items: Integration[] }>('/integrations') })
  const save = useMutation({
    mutationFn: () => post('/integrations', { provider: configuring!.provider, api_key: apiKey, base_url: baseUrl, enabled: true }),
    onSuccess: () => {
      toast('success', 'Integration saved', 'API key encrypted at rest')
      setConfiguring(null)
      setApiKey('')
      qc.invalidateQueries({ queryKey: ['integrations'] })
    },
    onError: (e) => toast('error', 'Save failed', apiErrorMessage(e)),
  })

  const test = async () => {
    if (!configuring) return
    setTestLoading(true)
    setTesting(null)
    try {
      const res = await post<any>('/integrations/test', {
        provider: configuring.provider,
        api_key: apiKey || (configuring.has_key ? 'existing' : ''),
        base_url: baseUrl,
      })
      setTesting(res)
      qc.invalidateQueries({ queryKey: ['integrations'] })
    } catch (e) {
      setTesting({ ok: false, message: apiErrorMessage(e), latency_ms: 0 })
    } finally {
      setTestLoading(false)
    }
  }

  const toggle = async (item: Integration) => {
    try {
      await post(`/integrations/test`, { provider: item.provider })
      qc.invalidateQueries({ queryKey: ['integrations'] })
    } catch { /* noop */ }
  }

  const items = (data?.items || []).filter((i) => tab === 'all' || i.category === tab)
  const categories = ['all', ...new Set((data?.items || []).map((i) => i.category))]

  return (
    <div>
      <PageHeader
        title="Integrations"
        subtitle="Connect LLM providers, literature APIs and reference managers — keys are encrypted at rest"
      />
      <Tabs tabs={[{ key: 'all', label: 'All' }, ...categories.filter((c) => c !== 'all').map((c) => ({ key: c, label: CATEGORY_LABELS[c] || c }))]} active={tab} onChange={setTab} />

      {isLoading ? (
        <div className="mt-4"><SkeletonRows rows={6} /></div>
      ) : (
        <div className="mt-4 grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {items.map((item) => (
            <Card key={item.provider} className="p-4">
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-3">
                  <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-raised text-accent"><Plug size={17} /></span>
                  <div>
                    <div className="text-sm font-semibold text-ink">{item.name}</div>
                    <div className="text-[10px] uppercase tracking-wider text-faint">{item.category}</div>
                  </div>
                </div>
                <StatusBadge status={item.status} health={item.health} />
              </div>
              <p className="mt-3 min-h-[32px] text-[11px] leading-relaxed text-muted">{item.description}</p>
              <div className="mt-3 flex items-center justify-between border-t border-line/10 pt-3 text-[11px] text-faint">
                <div className="flex items-center gap-3">
                  <span className="flex items-center gap-1"><Activity size={11} /> {item.usage_count} calls</span>
                  <span>{item.latency_ms ? `${item.latency_ms}ms` : '—'}</span>
                  <span className="flex items-center gap-1"><Key size={11} /> {item.has_key ? 'Key set' : 'No key'}</span>
                </div>
                <Button size="sm" variant="secondary" onClick={() => { setConfiguring(item); setApiKey(''); setBaseUrl(''); setTesting(null) }}>
                  Configure
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Dialog open={!!configuring} onClose={() => setConfiguring(null)} title={`Configure ${configuring?.name}`}>
        {configuring && (
          <div className="space-y-4">
            <div className="flex items-center gap-2 text-xs text-faint">
              <ExternalLink size={12} />
              {configuring.requires_key ? 'API key required' : 'No API key required'} · base URL: {configuring.base_url || 'default'}
            </div>
            {configuring.requires_key && (
              <div>
                <div className="mb-1.5 text-xs font-medium text-muted">API key {configuring.has_key ? '(leave blank to keep existing)' : ''}</div>
                <Input type="password" value={apiKey} onChange={(e) => setApiKey(e.target.value)} placeholder="sk-…" />
              </div>
            )}
            <div>
              <div className="mb-1.5 text-xs font-medium text-muted">Base URL (optional override)</div>
              <Input value={baseUrl} onChange={(e) => setBaseUrl(e.target.value)} placeholder="https://…" />
            </div>
            <div className="flex gap-2">
              <Button variant="secondary" icon={<FlaskConical size={14} />} onClick={test} loading={testLoading}>Test Connection</Button>
              <Button onClick={() => save.mutate()} loading={save.isPending}>Save</Button>
            </div>
            {testing && (
              <div className={`rounded-xl border p-3 text-xs ${testing.ok ? 'border-good/30 bg-good/10 text-good' : 'border-bad/30 bg-bad/10 text-bad'}`}>
                <div className="flex items-center gap-2 font-semibold">
                  {testing.ok ? <Check size={14} /> : <X size={14} />}
                  {testing.ok ? 'Connection OK' : 'Connection failed'} · {testing.latency_ms}ms
                </div>
                <div className="mt-1 opacity-80">{testing.message}</div>
              </div>
            )}
            {configuring.logs?.length > 0 && (
              <div>
                <div className="mb-1.5 text-xs font-semibold uppercase tracking-wider text-faint">Recent activity</div>
                <div className="max-h-32 space-y-1 overflow-y-auto">
                  {configuring.logs.slice(-5).reverse().map((log: any, i: number) => (
                    <div key={i} className="flex items-center justify-between rounded-lg bg-line/5 px-3 py-1.5 text-[10px]">
                      <span className={log.ok ? 'text-good' : 'text-bad'}>{log.action} · {log.ok ? 'ok' : 'failed'}</span>
                      <span className="text-faint">{log.message} · {log.latency_ms}ms</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </Dialog>
    </div>
  )
}

function StatusBadge({ status, health }: { status: string; health: string }) {
  const tone = status === 'configured' ? (health === 'ok' ? 'good' : health === 'down' ? 'bad' : 'warn') : 'neutral'
  return <Badge tone={tone as any}>{status.replace('_', ' ')}</Badge>
}
