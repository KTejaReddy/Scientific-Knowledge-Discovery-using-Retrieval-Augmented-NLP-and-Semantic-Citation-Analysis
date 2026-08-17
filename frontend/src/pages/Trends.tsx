import { useMemo, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { TrendingUp, TrendingDown, LineChart as LineIcon } from 'lucide-react'
import { get } from '@/lib/api'
import { PageHeader, Card, CardHeader, Badge, Select, SkeletonRows, Table, TRow, TCell } from '@/components/ui'
import { AreaTrend, MultiLine } from '@/components/charts'

export default function Trends() {
  const [selectedTopics, setSelectedTopics] = useState<string[]>([])

  const { data: pubs, isLoading: loadingPubs } = useQuery({ queryKey: ['trends-pubs'], queryFn: () => get<any>('/trends/publications') })
  const { data: emerging } = useQuery({ queryKey: ['trends-emerging'], queryFn: () => get<{ items: any[] }>('/trends/emerging') })
  const { data: keywords } = useQuery({ queryKey: ['trends-keywords'], queryFn: () => get<{ items: any[] }>('/trends/keywords') })
  const { data: forecast } = useQuery({ queryKey: ['trends-forecast'], queryFn: () => get<{ items: any[] }>('/trends/forecast') })

  const topicSeries = useMemo(() => {
    const series = (pubs?.topics || []).map((t: any) => ({ key: `t${t.topic_id}`, name: t.name, color: t.name.includes('Transform') ? '#6366f1' : undefined, data: t.data }))
    const filtered = selectedTopics.length ? series.filter((s: any) => selectedTopics.includes(s.name)) : series.slice(0, 5)
    // recharts needs merged rows
    const keys = filtered.map((s: any) => s.key)
    const years = Array.from(new Set(filtered.flatMap((s: any) => s.data.map((d: any) => d.year))))
    const merged = years.map((y) => {
      const row: Record<string, unknown> = { year: y }
      filtered.forEach((s: any) => {
        const hit = s.data.find((d: any) => d.year === y)
        row[s.key] = hit?.count ?? 0
      })
      return row
    })
    return { merged, keys: keys.map((k: string) => ({ key: k, name: filtered.find((s: any) => s.key === k)?.name || k })) }
  }, [pubs, selectedTopics])

  const toggleTopic = (name: string) => {
    setSelectedTopics((prev) => (prev.includes(name) ? prev.filter((t) => t !== name) : [...prev, name]))
  }

  return (
    <div>
      <PageHeader title="Research Trends" subtitle="Publication growth, emerging topics, keyword popularity and 5-year forecasts" />

      <div className="grid gap-4 lg:grid-cols-2">
        <Card className="p-5">
          <CardHeader
            title="Publication Growth"
            subtitle="Papers per year, split by venue"
            action={<Badge tone="info">{pubs?.papers_per_year?.at(-1)?.count} papers in {pubs?.papers_per_year?.at(-1)?.year}</Badge>}
          />
          {loadingPubs ? <SkeletonRows rows={3} /> : (
            <AreaTrend
              data={pubs.papers_per_year}
              xKey="year"
              series={[{ key: 'count', name: 'All papers', color: '#6366f1' }]}
            />
          )}
        </Card>

        <Card className="p-5">
          <CardHeader title="Topic Trajectories" subtitle="Click topics below to toggle series" />
          <div className="mb-3 flex flex-wrap gap-1.5">
            {(pubs?.topics || []).slice(0, 8).map((t: any) => (
              <button
                key={t.topic_id}
                onClick={() => toggleTopic(t.name)}
                className={`rounded-full border px-2.5 py-1 text-[11px] transition ${selectedTopics.includes(t.name) ? 'border-accent bg-accent/15 text-accent' : 'border-line/15 bg-raised/40 text-faint hover:text-muted'}`}
              >
                {t.name}
              </button>
            ))}
          </div>
          {loadingPubs ? <SkeletonRows rows={3} /> : (
            <MultiLine data={topicSeries.merged} xKey="year" series={topicSeries.keys} />
          )}
        </Card>
      </div>

      <div className="mt-4 grid gap-4 lg:grid-cols-2">
        <Card className="p-5">
          <CardHeader title="Emerging vs Declining Topics" subtitle="Growth rate over recent publication windows" />
          {!emerging?.items?.length ? <SkeletonRows rows={4} /> : (
            <Table headers={['Topic', 'Recent', 'Prior', 'Growth', 'Signal']}>
              {emerging.items.slice(0, 10).map((t) => (
                <TRow key={t.topic_id}>
                  <TCell>
                    <span className="flex items-center gap-2 font-medium text-ink">
                      <span className="h-2.5 w-2.5 rounded-full" style={{ background: t.color }} />
                      {t.name}
                    </span>
                  </TCell>
                  <TCell className="font-mono text-muted">{t.recent_papers}</TCell>
                  <TCell className="font-mono text-muted">{t.prior_papers}</TCell>
                  <TCell><span className={`font-mono ${t.growth_rate >= 0 ? 'text-good' : 'text-bad'}`}>{(t.growth_rate * 100).toFixed(0)}%</span></TCell>
                  <TCell>
                    {t.is_emerging ? <Badge tone="good"><TrendingUp size={10} /> Emerging</Badge> : t.is_declining ? <Badge tone="bad"><TrendingDown size={10} /> Declining</Badge> : <Badge tone="neutral">Stable</Badge>}
                  </TCell>
                </TRow>
              ))}
            </Table>
          )}
        </Card>

        <Card className="p-5">
          <CardHeader title="Top Keywords Momentum" subtitle="Yearly mention frequency of leading keywords" action={<LineIcon size={14} className="text-faint" />} />
          {!keywords?.items?.length ? <SkeletonRows rows={4} /> : (
            <Table headers={['Keyword', 'Total', 'Latest year', 'Trend']}>
              {keywords.items.slice(0, 8).map((k) => {
                const data = k.data || []
                const latest = data.at(-1)
                const prev = data.at(-2)
                const delta = latest && prev ? latest.count - prev.count : 0
                return (
                  <TRow key={k.keyword}>
                    <TCell className="font-medium text-ink">{k.keyword}</TCell>
                    <TCell className="font-mono text-muted">{data.reduce((a: number, d: any) => a + d.count, 0)}</TCell>
                    <TCell className="font-mono text-muted">{latest?.count ?? 0}</TCell>
                    <TCell><span className={`font-mono text-xs ${delta >= 0 ? 'text-good' : 'text-bad'}`}>{delta >= 0 ? '+' : ''}{delta}</span></TCell>
                  </TRow>
                )
              })}
            </Table>
          )}
        </Card>
      </div>

      <Card className="mt-4 p-5">
        <CardHeader title="5-Year Research Forecast" subtitle="Linear-regression extrapolation of topic publication counts (dashed = forecast)" action={<Badge tone="accent">Regression</Badge>} />
        {!forecast?.items?.length ? <SkeletonRows rows={3} /> : (
          <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
            {forecast.items.slice(0, 6).map((f) => {
              const merged = [
                ...f.history.map((h: any) => ({ year: h.year, history: h.count, forecast: null as number | null })),
                ...f.forecast.map((h: any) => ({ year: h.year, history: null as number | null, forecast: h.count })),
              ]
              return (
                <div key={f.topic_id} className="rounded-xl border border-line/10 p-3">
                  <div className="mb-2 flex items-center justify-between text-xs">
                    <span className="font-semibold text-ink">{f.name}</span>
                    <Badge tone={f.slope >= 0 ? 'good' : 'bad'}>slope {f.slope > 0 ? '+' : ''}{f.slope}/yr</Badge>
                  </div>
                  <MultiLine data={merged} xKey="year" series={[
                    { key: 'history', name: 'Actual', color: '#6366f1' },
                    { key: 'forecast', name: 'Forecast', color: '#f472b6' },
                  ]} height={160} />
                </div>
              )
            })}
          </div>
        )}
      </Card>
    </div>
  )
}
