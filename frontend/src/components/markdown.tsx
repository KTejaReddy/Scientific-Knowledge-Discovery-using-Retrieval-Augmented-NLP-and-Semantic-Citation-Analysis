import { Fragment, type ReactNode } from 'react'

function inline(text: string): ReactNode[] {
  const parts: ReactNode[] = []
  // bold **x**
  const boldRe = /\*\*(.+?)\*\*/g
  let last = 0
  let m: RegExpExecArray | null
  let key = 0
  while ((m = boldRe.exec(text)) !== null) {
    if (m.index > last) parts.push(text.slice(last, m.index))
    parts.push(<strong key={key++} className="font-semibold text-ink">{m[1]}</strong>)
    last = m.index + m[0].length
  }
  if (last < text.length) parts.push(text.slice(last))
  return parts
}

export function Markdown({ text }: { text: string }) {
  const lines = text.split('\n')
  const blocks: ReactNode[] = []
  let list: string[] = []
  let quote: string[] = []
  let code: string[] = []
  let inCode = false
  let key = 0

  const flushList = () => {
    if (list.length) {
      blocks.push(
        <ul key={key++} className="my-2 space-y-1.5 pl-4">
          {list.map((li, i) => (
            <li key={i} className="flex gap-2 text-sm leading-relaxed text-slate-300">
              <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />
              <span>{inline(li)}</span>
            </li>
          ))}
        </ul>,
      )
      list = []
    }
  }
  const flushQuote = () => {
    if (quote.length) {
      blocks.push(
        <blockquote key={key++} className="my-2 border-l-2 border-accent/50 pl-3 text-sm italic text-slate-400">
          {quote.map((q, i) => <p key={i}>{inline(q)}</p>)}
        </blockquote>,
      )
      quote = []
    }
  }

  for (const line of lines) {
    if (line.startsWith('```')) {
      flushList(); flushQuote()
      if (inCode) {
        blocks.push(<pre key={key++} className="my-2 overflow-x-auto rounded-lg bg-black/40 p-3 text-xs text-emerald-300">{code.join('\n')}</pre>)
        code = []; inCode = false
      } else { inCode = true }
      continue
    }
    if (inCode) { code.push(line); continue }
    if (line.startsWith('### ')) { flushList(); flushQuote(); blocks.push(<h4 key={key++} className="mt-3 mb-1.5 text-sm font-bold text-ink">{inline(line.slice(4))}</h4>); continue }
    if (line.startsWith('## ')) { flushList(); flushQuote(); blocks.push(<h3 key={key++} className="mt-4 mb-2 text-base font-bold text-ink">{inline(line.slice(3))}</h3>); continue }
    if (line.startsWith('# ')) { flushList(); flushQuote(); blocks.push(<h2 key={key++} className="mt-4 mb-2 text-lg font-bold text-ink">{inline(line.slice(2))}</h2>); continue }
    if (line.startsWith('> ')) { quote.push(line.slice(2)); continue }
    if (line.startsWith('- ') || line.startsWith('* ')) { list.push(line.slice(2)); continue }
    if (line.startsWith('|') && line.includes('---')) { flushList(); flushQuote(); continue }
    if (line.startsWith('|')) { flushList(); flushQuote(); blocks.push(<div key={key++} className="my-1.5 text-sm leading-relaxed text-slate-300">{inline(line.slice(1, -1).split('|').join(' · '))}</div>); continue }
    if (line.trim() === '') { flushList(); flushQuote(); continue }
    flushList(); flushQuote()
    blocks.push(<p key={key++} className="my-1.5 text-sm leading-relaxed text-slate-300">{inline(line)}</p>)
  }
  flushList(); flushQuote()
  if (code.length) blocks.push(<pre key={key++} className="my-2 overflow-x-auto rounded-lg bg-black/40 p-3 text-xs text-emerald-300">{code.join('\n')}</pre>)
  return <Fragment>{blocks}</Fragment>
}
