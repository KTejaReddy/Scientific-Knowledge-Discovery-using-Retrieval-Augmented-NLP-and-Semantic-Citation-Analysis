import { forwardRef, useEffect, useRef, useState, type ButtonHTMLAttributes, type InputHTMLAttributes, type ReactNode, type SelectHTMLAttributes, type TextareaHTMLAttributes } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { ChevronLeft, ChevronRight, Check, Copy, Inbox, Loader2, X } from 'lucide-react'
import { clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'

export const cx = (...args: (string | false | null | undefined)[]) => twMerge(clsx(args))

/* ------------------------------- Button --------------------------------- */
type ButtonVariant = 'primary' | 'secondary' | 'ghost' | 'outline' | 'danger' | 'subtle'

export function Button({
  variant = 'primary',
  size = 'md',
  loading,
  icon,
  className,
  children,
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: ButtonVariant
  size?: 'sm' | 'md' | 'lg'
  loading?: boolean
  icon?: ReactNode
}) {
  const variants: Record<ButtonVariant, string> = {
    primary: 'gradient-bg text-white shadow-glow hover:opacity-90',
    secondary: 'bg-raised text-ink border border-line/15 hover:bg-line/10',
    ghost: 'text-muted hover:text-ink hover:bg-line/10',
    outline: 'border border-line/20 text-ink hover:border-accent/50 hover:text-accent',
    danger: 'bg-bad/15 text-bad border border-bad/30 hover:bg-bad/25',
    subtle: 'bg-accent/12 text-accent hover:bg-accent/20',
  }
  const sizes = { sm: 'h-8 px-3 text-xs', md: 'h-9.5 px-4 text-sm', lg: 'h-11 px-6 text-sm' }
  return (
    <button
      className={cx(
        'ring-focus inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-all active:scale-[0.98] disabled:pointer-events-none disabled:opacity-50',
        variants[variant],
        sizes[size],
        className,
      )}
      disabled={loading || props.disabled}
      {...props}
    >
      {loading ? <Loader2 size={15} className="animate-spin" /> : icon}
      {children}
    </button>
  )
}

/* -------------------------------- Card ---------------------------------- */
export function Card({ className, children, hover, onClick }: { className?: string; children: ReactNode; hover?: boolean; onClick?: () => void }) {
  return (
    <div className={cx('card', hover && 'card-hover', onClick && 'cursor-pointer', className)} onClick={onClick}>
      {children}
    </div>
  )
}

export function CardHeader({ title, subtitle, action, className }: { title: ReactNode; subtitle?: ReactNode; action?: ReactNode; className?: string }) {
  return (
    <div className={cx('mb-4 flex items-start justify-between gap-3', className)}>
      <div>
        <h3 className="text-sm font-semibold text-ink">{title}</h3>
        {subtitle && <p className="mt-0.5 text-xs text-faint">{subtitle}</p>}
      </div>
      {action}
    </div>
  )
}

/* -------------------------------- Badge --------------------------------- */
type BadgeTone = 'accent' | 'good' | 'warn' | 'bad' | 'info' | 'neutral'
export function Badge({ tone = 'neutral', children, className }: { tone?: BadgeTone; children: ReactNode; className?: string }) {
  const tones: Record<BadgeTone, string> = {
    accent: 'bg-accent/15 text-accent border-accent/25',
    good: 'bg-good/15 text-good border-good/25',
    warn: 'bg-warn/15 text-warn border-warn/25',
    bad: 'bg-bad/15 text-bad border-bad/25',
    info: 'bg-info/15 text-info border-info/25',
    neutral: 'bg-line/10 text-muted border-line/15',
  }
  return (
    <span className={cx('inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-medium', tones[tone], className)}>
      {children}
    </span>
  )
}

/* ------------------------------- Inputs --------------------------------- */
const fieldBase =
  'w-full rounded-lg border border-line/15 bg-raised/60 px-3 text-sm text-ink placeholder:text-faint transition focus:border-accent/60 focus:outline-none focus:ring-2 focus:ring-accent/20'

export const Input = forwardRef<HTMLInputElement, InputHTMLAttributes<HTMLInputElement>>(function Input({ className, ...props }, ref) {
  return <input ref={ref} className={cx(fieldBase, 'h-9.5', className)} {...props} />
})

export const Textarea = forwardRef<HTMLTextAreaElement, TextareaHTMLAttributes<HTMLTextAreaElement>>(function Textarea({ className, ...props }, ref) {
  return <textarea ref={ref} className={cx(fieldBase, 'min-h-[90px] py-2.5', className)} {...props} />
})

export const Select = forwardRef<HTMLSelectElement, SelectHTMLAttributes<HTMLSelectElement>>(function Select({ className, children, ...props }, ref) {
  return (
    <select ref={ref} className={cx(fieldBase, 'h-9.5 appearance-none pr-8 bg-[url("data:image/svg+xml;charset=utf-8,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 width=%2712%27 height=%2712%27 viewBox=%270 0 24 24%27 fill=%27none%27 stroke=%27%2394a3b8%27 stroke-width=%272%27%3E%3Cpath d=%27m6 9 6 6 6-6%27/%3E%3C/svg%3E")] bg-[position:right_10px_center] bg-no-repeat', className)} {...props}>
      {children}
    </select>
  )
})

export function Field({ label, children, hint }: { label: string; children: ReactNode; hint?: string }) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-xs font-medium text-muted">{label}</span>
      {children}
      {hint && <span className="mt-1 block text-[11px] text-faint">{hint}</span>}
    </label>
  )
}

/* ------------------------------- Switch --------------------------------- */
export function Switch({ checked, onChange, label }: { checked: boolean; onChange: (v: boolean) => void; label?: string }) {
  return (
    <button
      type="button"
      onClick={() => onChange(!checked)}
      className="inline-flex items-center gap-2"
    >
      <span
        className={cx(
          'relative h-5.5 w-10 rounded-full border transition-colors',
          checked ? 'gradient-bg border-transparent' : 'border-line/25 bg-raised',
        )}
      >
        <span
          className={cx(
            'absolute top-0.5 h-4 w-4 rounded-full bg-white shadow transition-all',
            checked ? 'left-[22px]' : 'left-0.5',
          )}
        />
      </span>
      {label && <span className="text-sm text-muted">{label}</span>}
    </button>
  )
}

/* ------------------------------- Dialog --------------------------------- */
export function Dialog({ open, onClose, title, children, wide }: { open: boolean; onClose: () => void; title: ReactNode; children: ReactNode; wide?: boolean }) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onClose()
    if (open) window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open, onClose])
  return (
    <AnimatePresence>
      {open && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-sm"
          onClick={onClose}
        >
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 12 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.97, y: 8 }}
            transition={{ type: 'spring', stiffness: 320, damping: 28 }}
            className={cx('glass max-h-[88vh] w-full overflow-y-auto rounded-2xl p-6 shadow-card', wide ? 'max-w-4xl' : 'max-w-lg')}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-base font-bold text-ink">{title}</h3>
              <button className="text-faint transition hover:text-ink" onClick={onClose}>
                <X size={18} />
              </button>
            </div>
            {children}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}

/* -------------------------------- Tabs ---------------------------------- */
export function Tabs({ tabs, active, onChange }: { tabs: { key: string; label: ReactNode; count?: number }[]; active: string; onChange: (k: string) => void }) {
  return (
    <div className="flex flex-wrap gap-1 rounded-xl border border-line/10 bg-surface/40 p-1">
      {tabs.map((t) => (
        <button
          key={t.key}
          onClick={() => onChange(t.key)}
          className={cx(
            'flex items-center gap-2 rounded-lg px-3.5 py-1.5 text-xs font-medium transition-all',
            active === t.key ? 'bg-accent/15 text-accent shadow-glow' : 'text-muted hover:bg-line/10 hover:text-ink',
          )}
        >
          {t.label}
          {t.count !== undefined && (
            <span className={cx('rounded-full px-1.5 py-0.5 text-[10px]', active === t.key ? 'bg-accent/25 text-accent' : 'bg-line/10 text-faint')}>
              {t.count}
            </span>
          )}
        </button>
      ))}
    </div>
  )
}

/* ------------------------------- Table ---------------------------------- */
export function Table({ headers, children }: { headers: ReactNode[]; children: ReactNode }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b border-line/10 text-xs uppercase tracking-wider text-faint">
            {headers.map((h, i) => (
              <th key={i} className="px-4 py-3 font-semibold">{h}</th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-line/5">{children}</tbody>
      </table>
    </div>
  )
}

export function TRow({ children, onClick, className }: { children: ReactNode; onClick?: () => void; className?: string }) {
  return (
    <tr
      className={cx('transition-colors hover:bg-line/5', onClick && 'cursor-pointer', className)}
      onClick={onClick}
    >
      {children}
    </tr>
  )
}

export function TCell({ children, className }: { children?: ReactNode; className?: string }) {
  return <td className={cx('px-4 py-3 text-ink', className)}>{children}</td>
}

/* ------------------------------ Skeleton --------------------------------- */
export function Skeleton({ className }: { className?: string }) {
  return <div className={cx('skeleton', className)} />
}

export function SkeletonRows({ rows = 4 }: { rows?: number }) {
  return (
    <div className="space-y-3">
      {Array.from({ length: rows }).map((_, i) => (
        <Skeleton key={i} className="h-14 w-full" />
      ))}
    </div>
  )
}

/* ------------------------------ Stat card -------------------------------- */
export function StatCard({ icon, label, value, sub, accent }: { icon: ReactNode; label: string; value: ReactNode; sub?: ReactNode; accent?: string }) {
  return (
    <Card className="fade-up p-4" hover>
      <div className="flex items-center justify-between">
        <span className="flex h-10 w-10 items-center justify-center rounded-xl text-lg" style={{ background: `${accent || '#6366f1'}22`, color: accent || 'rgb(var(--c-accent))' }}>
          {icon}
        </span>
        {sub}
      </div>
      <div className="mt-3 font-mono text-2xl font-bold tracking-tight text-ink">{value}</div>
      <div className="mt-1 text-xs text-faint">{label}</div>
    </Card>
  )
}

/* ----------------------------- Empty state ------------------------------- */
export function EmptyState({ icon, title, message, action }: { icon?: ReactNode; title: string; message?: string; action?: ReactNode }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-line/15 py-16 text-center">
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-line/5 text-faint">
        {icon || <Inbox size={24} />}
      </div>
      <h3 className="mt-4 text-sm font-semibold text-ink">{title}</h3>
      {message && <p className="mt-1 max-w-sm text-xs text-faint">{message}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  )
}

/* ----------------------------- Pagination -------------------------------- */
export function Pagination({ page, pages, onPage, total }: { page: number; pages: number; onPage: (p: number) => void; total?: number }) {
  if (pages <= 1) return null
  return (
    <div className="flex items-center justify-between pt-4 text-xs text-faint">
      <span>{total !== undefined ? `${total.toLocaleString()} results` : `Page ${page} of ${pages}`}</span>
      <div className="flex items-center gap-1">
        <Button variant="secondary" size="sm" disabled={page <= 1} onClick={() => onPage(page - 1)}>
          <ChevronLeft size={14} /> Prev
        </Button>
        <span className="px-2 font-mono">{page} / {pages}</span>
        <Button variant="secondary" size="sm" disabled={page >= pages} onClick={() => onPage(page + 1)}>
          Next <ChevronRight size={14} />
        </Button>
      </div>
    </div>
  )
}

/* ------------------------------ Score bar -------------------------------- */
export function ScoreBar({ value, label }: { value: number; label?: string }) {
  const pct = Math.max(2, Math.min(100, value * 100))
  return (
    <div className="flex items-center gap-2">
      <div className="h-1.5 w-20 overflow-hidden rounded-full bg-line/10">
        <div className="gradient-bg h-full rounded-full" style={{ width: `${pct}%` }} />
      </div>
      {label ? <span className="text-[11px] text-faint">{label}</span> : <span className="font-mono text-[11px] text-accent">{(value * 100).toFixed(1)}%</span>}
    </div>
  )
}

/* ----------------------------- Copy button ------------------------------- */
export function CopyButton({ text, className }: { text: string; className?: string }) {
  const [copied, setCopied] = useState(false)
  return (
    <button
      className={cx('text-faint transition hover:text-ink', className)}
      onClick={() => {
        navigator.clipboard.writeText(text).then(() => {
          setCopied(true)
          setTimeout(() => setCopied(false), 1400)
        })
      }}
      title="Copy"
    >
      {copied ? <Check size={14} className="text-good" /> : <Copy size={14} />}
    </button>
  )
}

/* ------------------------------- Avatar ---------------------------------- */
export function Avatar({ name, size = 32 }: { name: string; size?: number }) {
  const initials = name.split(' ').map((p) => p[0]).slice(0, 2).join('').toUpperCase()
  const hue = (name.charCodeAt(0) * 47 + name.length * 13) % 360
  return (
    <span
      className="inline-flex shrink-0 items-center justify-center rounded-full font-semibold text-white"
      style={{ width: size, height: size, fontSize: size * 0.38, background: `linear-gradient(135deg, hsl(${hue} 70% 55%), hsl(${(hue + 60) % 360} 70% 45%))` }}
    >
      {initials}
    </span>
  )
}

/* ------------------------------ Dropdown --------------------------------- */
export function Dropdown({ trigger, items }: { trigger: ReactNode; items: { label: string; onClick: () => void; danger?: boolean; icon?: ReactNode }[] }) {
  const [open, setOpen] = useState(false)
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false)
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])
  return (
    <div className="relative" ref={ref}>
      <div onClick={() => setOpen((v) => !v)}>{trigger}</div>
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0, y: -6, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -6, scale: 0.97 }}
            className="glass absolute right-0 z-40 mt-2 w-52 overflow-hidden rounded-xl p-1 shadow-card"
          >
            {items.map((item, i) => (
              <button
                key={i}
                className={cx(
                  'flex w-full items-center gap-2 rounded-lg px-3 py-2 text-left text-xs font-medium transition',
                  item.danger ? 'text-bad hover:bg-bad/10' : 'text-muted hover:bg-line/10 hover:text-ink',
                )}
                onClick={() => {
                  setOpen(false)
                  item.onClick()
                }}
              >
                {item.icon}
                {item.label}
              </button>
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

/* ----------------------------- Progress bar ------------------------------ */
export function Progress({ value, label }: { value: number; label?: string }) {
  return (
    <div className="w-full">
      {label && <div className="mb-1 flex justify-between text-[11px] text-faint"><span>{label}</span><span>{value}%</span></div>}
      <div className="h-1.5 w-full overflow-hidden rounded-full bg-line/10">
        <div className="gradient-bg h-full rounded-full transition-all duration-500" style={{ width: `${Math.max(2, Math.min(100, value))}%` }} />
      </div>
    </div>
  )
}

/* ------------------------------ Section title ---------------------------- */
export function PageHeader({ title, subtitle, actions }: { title: ReactNode; subtitle?: ReactNode; actions?: ReactNode }) {
  return (
    <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
      <div className="fade-up">
        <h1 className="text-2xl font-bold tracking-tight text-ink">{title}</h1>
        {subtitle && <p className="mt-1 text-sm text-faint">{subtitle}</p>}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
    </div>
  )
}
