import { useQuery } from '@tanstack/react-query'
import { CalendarRange } from 'lucide-react'
import { get } from '@/lib/api'
import { PageHeader, Card, CardHeader, Badge, SkeletonRows, EmptyState } from '@/components/ui'
import { AreaTrend, Bars } from '@/components/charts'

export default function Timeline() {
  const { data, isLoading } = useQuery({ queryKey: ['timeline'], queryFn: () => get<any>('/timeline') })

  const years = data?.years || []
  const totals = years.map((y: any) => ({ year: y.year, count: y.papers }))
  const citations = years.map((y: any) => ({ year: y.year, count: y.avg_citations }))

  return (
    <div>
      <PageHeader
        title="Research Timeline"
        subtitle="The evolution of science in your corpus, year by year"
      />

      <div className="grid gap-4 lg:grid-cols-2">
        <Card className="p-5">
          <CardHeader title="Publication Timeline" subtitle="Papers published per year" />
          {isLoading ? <SkeletonRows rows={3} /> : <AreaTrend data={totals} xKey="year" series={[{ key: 'count', name: 'Papers', color: '#6366f1' }]} height={260} />}
        </Card>
        <Card className="p-5">
          <CardHeader title="Average Impact" subtitle="Mean citations per paper by year of publication" />
          {isLoading ? <SkeletonRows rows={3} /> : <Bars data={citations} xKey="year" yKey="count" color="#22d3ee" height={260} />}
        </Card>
      </div>

      <Card className="mt-4 p-5">
        <CardHeader title="Milestone Strip" subtitle="Scroll through the years — tap a year to see its topic mix" />
        {isLoading ? (
          <SkeletonRows rows={3} />
        ) : !years.length ? (
          <EmptyState icon={<CalendarRange size={22} />} title="No timeline data" />
        ) : (
          <div className="relative space-y-0">
            <div className="absolute left-0 right-0 top-[7px] h-0.5 bg-gradient-to-r from-accent/40 via-accent2/40 to-accent/40" />
            <div className="relative flex justify-between">
              {years.map((y: any) => (
                <div key={y.year} className="flex flex-col items-center gap-2">
                  <span className="relative z-10 h-3.5 w-3.5 rounded-full border-2 border-accent bg-base" title={`${y.year}: ${y.papers} papers`} />
                  <div className="mt-1 w-20 text-center">
                    <div className="font-mono text-xs font-bold text-ink">{y.year}</div>
                    <div className="text-[10px] text-faint">{y.papers} papers</div>
                  </div>
                </div>
              ))}
            </div>
            <div className="mt-8 space-y-3">
              {years.slice(-6).reverse().map((y: any) => (
                <div key={y.year} className="rounded-xl border border-line/10 bg-surface/40 p-4">
                  <div className="flex items-center justify-between">
                    <Badge tone="accent">{y.year}</Badge>
                    <span className="text-[11px] text-faint">{y.papers} papers · avg {y.avg_citations} citations</span>
                  </div>
                  <div className="mt-2 flex flex-wrap gap-1.5">
                    {[...y.topics]
                      .sort((a: any, b: any) => b.count - a.count)
                      .slice(0, 6)
                      .filter((t: any) => t.count > 0)
                      .map((t: any) => (
                        <span key={t.name} className="rounded-md bg-raised px-2 py-0.5 text-[10px] text-muted">
                          {t.name} <span className="font-mono text-accent">{t.count}</span>
                        </span>
                      ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </Card>
    </div>
  )
}
