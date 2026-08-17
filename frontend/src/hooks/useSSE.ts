import { useRef, useState } from 'react'
import { TOKEN_KEY } from '@/lib/api'

export interface StreamMeta {
  session_id: number
  message_id: number
  citations: { paper_id: number; title: string; year: number; authors: string[]; score: number }[]
  chunks: { paper_id: number; title: string; text: string; score: number }[]
  confidence: number
  model: string
  latency_ms: number
  tokens: number
}

export function useStreamChat() {
  const [text, setText] = useState('')
  const [meta, setMeta] = useState<StreamMeta | null>(null)
  const [status, setStatus] = useState<'idle' | 'streaming' | 'done' | 'error'>('idle')
  const abortRef = useRef<AbortController | null>(null)

  async function send(sessionId: number | null, message: string) {
    abortRef.current = new AbortController()
    setText('')
    setMeta(null)
    setStatus('streaming')
    try {
      const resp = await fetch('/api/v1/chat/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem(TOKEN_KEY) || ''}`,
        },
        body: JSON.stringify({ session_id: sessionId, message }),
        signal: abortRef.current.signal,
      })
      if (!resp.ok || !resp.body) throw new Error(`HTTP ${resp.status}`)
      const reader = resp.body.getReader()
      const decoder = new TextDecoder()
      let buf = ''
      for (;;) {
        const { done, value } = await reader.read()
        if (done) break
        buf += decoder.decode(value, { stream: true })
        const events = buf.split('\n\n')
        buf = events.pop() || ''
        for (const ev of events) {
          if (!ev.startsWith('data:')) continue
          const data = ev.slice(5).trim()
          if (data === '[DONE]') continue
          try {
            const obj = JSON.parse(data)
            if (obj.type === 'token') setText((prev) => prev + (obj.text || ''))
            if (obj.type === 'done') {
              setMeta(obj.meta as StreamMeta)
              setStatus('done')
            }
          } catch {
            /* partial JSON — ignore */
          }
        }
      }
      if (status !== 'done') setStatus('done')
    } catch {
      setStatus('error')
    }
  }

  return { text, meta, status, send, stop: () => abortRef.current?.abort() }
}
