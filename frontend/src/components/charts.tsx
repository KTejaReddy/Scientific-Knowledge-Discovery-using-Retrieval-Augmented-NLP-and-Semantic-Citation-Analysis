import { ResponsiveContainer, AreaChart, Area, BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts'

const tooltipStyle = {
  background: 'rgba(17,20,33,0.95)',
  border: '1px solid rgba(148,163,184,0.15)',
  borderRadius: '10px',
  fontSize: '12px',
  color: 'rgb(226,232,240)',
  boxShadow: '0 10px 30px rgba(0,0,0,0.5)',
}

const PALETTE = ['#6366f1', '#22d3ee', '#a78bfa', '#f472b6', '#fb923c', '#4ade80', '#facc15', '#38bdf8', '#f87171', '#c084fc', '#2dd4bf', '#e879f9']

export function AreaTrend({ data, xKey, series, height = 260 }: { data: any[]; xKey: string; series: { key: string; color?: string; name?: string }[]; height?: number }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <defs>
          {series.map((s) => (
            <linearGradient key={s.key} id={`grad-${s.key}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={s.color || '#6366f1'} stopOpacity={0.35} />
              <stop offset="100%" stopColor={s.color || '#6366f1'} stopOpacity={0} />
            </linearGradient>
          ))}
        </defs>
        <CartesianGrid strokeDasharray="3 3" vertical={false} />
        <XAxis dataKey={xKey} tickLine={false} axisLine={false} dy={6} />
        <YAxis tickLine={false} axisLine={false} width={36} />
        <Tooltip contentStyle={tooltipStyle} />
        <Legend wrapperStyle={{ fontSize: 11 }} />
        {series.map((s) => (
          <Area key={s.key} type="monotone" dataKey={s.key} name={s.name || s.key} stroke={s.color || '#6366f1'} strokeWidth={2} fill={`url(#grad-${s.key})`} />
        ))}
      </AreaChart>
    </ResponsiveContainer>
  )
}

export function MultiLine({ data, xKey, series, height = 260 }: { data: any[]; xKey: string; series: { key: string; color?: string; name?: string }[]; height?: number }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" vertical={false} />
        <XAxis dataKey={xKey} tickLine={false} axisLine={false} dy={6} />
        <YAxis tickLine={false} axisLine={false} width={36} />
        <Tooltip contentStyle={tooltipStyle} />
        <Legend wrapperStyle={{ fontSize: 11 }} />
        {series.map((s, i) => (
          <Line key={s.key} type="monotone" dataKey={s.key} name={s.name || s.key} stroke={s.color || PALETTE[i % PALETTE.length]} strokeWidth={2} dot={false} />
        ))}
      </LineChart>
    </ResponsiveContainer>
  )
}

export function Bars({ data, xKey, yKey, color = '#6366f1', height = 280, horizontal }: { data: any[]; xKey: string; yKey: string; color?: string; height?: number; horizontal?: boolean }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} layout={horizontal ? 'vertical' : 'horizontal'} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" vertical={!horizontal} horizontal={horizontal} />
        {horizontal ? (
          <>
            <XAxis type="number" tickLine={false} axisLine={false} />
            <YAxis type="category" dataKey={xKey} tickLine={false} axisLine={false} width={140} tick={{ fontSize: 11 }} />
          </>
        ) : (
          <>
            <XAxis dataKey={xKey} tickLine={false} axisLine={false} dy={6} tick={{ fontSize: 11 }} />
            <YAxis tickLine={false} axisLine={false} width={36} />
          </>
        )}
        <Tooltip contentStyle={tooltipStyle} cursor={{ fill: 'rgba(148,163,184,0.06)' }} />
        <Bar dataKey={yKey} fill={color} radius={[6, 6, 0, 0]} maxBarSize={34} />
      </BarChart>
    </ResponsiveContainer>
  )
}

export function Donut({ data, height = 260, innerRadius = 55, outerRadius = 80 }: { data: { name: string; value: number }[]; height?: number; innerRadius?: number; outerRadius?: number }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <PieChart>
        <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={innerRadius} outerRadius={outerRadius} paddingAngle={2} stroke="transparent">
          {data.map((_, i) => (
            <Cell key={i} fill={PALETTE[i % PALETTE.length]} />
          ))}
        </Pie>
        <Tooltip contentStyle={tooltipStyle} />
        <Legend wrapperStyle={{ fontSize: 11 }} />
      </PieChart>
    </ResponsiveContainer>
  )
}

export function miniSparkline(data: number[], color = '#6366f1'): { data: { i: number; v: number }[]; color: string } {
  return { data: data.map((v, i) => ({ i, v })), color }
}

export { PALETTE }
