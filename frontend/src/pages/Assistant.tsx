import { useEffect, useRef, useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { MessageSquareText, Plus, Send, Sparkles, X, Trash2, FileText } from 'lucide-react'
import { get, post, del, apiErrorMessage } from '@/lib/api'
import type { ChatSession, ChatMessage } from '@/lib/types'
import { PageHeader, Card, Button, Badge, SkeletonRows, EmptyState, Avatar } from '@/components/ui'
import { Markdown } from '@/components/markdown'
import { useStreamChat } from '@/hooks/useSSE'
import { useToast } from '@/lib/toast'

const SUGGESTIONS = [
  'What are the latest transformer-based language models?',
  'Compare BERT and RoBERTa.',
  'What research gaps exist in medical NLP?',
  'How is retrieval-augmented generation used in question answering?',
]

export default function Assistant() {
  const qc = useQueryClient()
  const toast = useToast().push
  const [sessionId, setSessionId] = useState<number | null>(null)
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const { text, meta, status, send, stop } = useStreamChat()
  const bottomRef = useRef<HTMLDivElement>(null)

  const { data: sessions } = useQuery({ queryKey: ['sessions'], queryFn: () => get<{ items: ChatSession[] }>('/chat/sessions') })
  const { data: history } = useQuery({
    queryKey: ['messages', sessionId],
    queryFn: () => get<{ items: ChatMessage[] }>(`/chat/sessions/${sessionId}/messages`),
    enabled: !!sessionId,
  })

  useEffect(() => {
    if (history?.items) {
      setMessages(history.items)
      bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
    }
  }, [history])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [text, status])

  const newSession = useMutation({
    mutationFn: () => post<{ id: number }>('/chat/sessions', { title: 'New conversation' }),
    onSuccess: (res) => {
      setSessionId(res.id)
      setMessages([])
      qc.invalidateQueries({ queryKey: ['sessions'] })
    },
  })

  const removeSession = useMutation({
    mutationFn: (id: number) => del(`/chat/sessions/${id}`),
    onSuccess: () => {
      if (sessionId) setSessionId(null)
      setMessages([])
      qc.invalidateQueries({ queryKey: ['sessions'] })
    },
  })

  const submit = async (textToSend?: string) => {
    const message = (textToSend ?? input).trim()
    if (!message || status === 'streaming') return
    setInput('')
    setMessages((prev) => [...prev, { id: Date.now(), role: 'user', content: message, citations: [], chunks: [], confidence: 0, model: '', latency_ms: 0, tokens: 0 }])
    const res = await send(sessionId, message)
    if (res === undefined) {
      // stream hook manages state; reload history when done
    }
  }

  useEffect(() => {
    if (meta && (status === 'done')) {
      qc.invalidateQueries({ queryKey: ['sessions'] })
      qc.invalidateQueries({ queryKey: ['messages', sessionId] })
    }
  }, [meta, status, sessionId, qc])

  type DisplayMessage = ChatMessage & { streaming?: boolean; meta?: typeof meta }
  const renderedMessages: DisplayMessage[] = [
    ...messages,
    ...(text || status === 'streaming' || status === 'done'
      ? [{ id: Date.now() + 1, role: 'assistant' as const, content: text, streaming: status !== 'done', meta: status === 'done' ? meta : null } as DisplayMessage]
      : []),
  ]

  return (
    <div>
      <PageHeader
        title={
          <>
            AI Research <span className="gradient-text">Assistant</span>
          </>
        }
        subtitle="Grounded answers with citations over your research corpus — every claim traceable to a source"
        actions={
          <>
            <Button variant="secondary" icon={<Plus size={15} />} onClick={() => newSession.mutate()} loading={newSession.isPending}>New session</Button>
          </>
        }
      />

      <div className="grid gap-6 lg:grid-cols-[280px_1fr]">
        {/* Session list */}
        <div className="space-y-2">
          {sessions?.items.map((s) => (
            <button
              key={s.id}
              onClick={() => setSessionId(s.id)}
              className={`group flex w-full items-center justify-between gap-2 rounded-xl border p-3 text-left transition ${sessionId === s.id ? 'border-accent/40 bg-accent/10' : 'border-line/10 bg-surface/40 hover:border-line/25'}`}
            >
              <div className="min-w-0">
                <div className="truncate text-xs font-semibold text-ink">{s.title}</div>
                <div className="mt-0.5 text-[10px] text-faint">{s.message_count} messages</div>
              </div>
              <X size={13} className="shrink-0 text-faint opacity-0 transition hover:text-bad group-hover:opacity-100" onClick={(e) => { e.stopPropagation(); removeSession.mutate(s.id) }} />
            </button>
          ))}
          {!sessions?.items?.length && <p className="px-2 text-xs text-faint">No sessions yet — start a conversation.</p>}
        </div>

        {/* Chat area */}
        <Card className="flex h-[calc(100vh-190px)] flex-col overflow-hidden">
          <div className="flex-1 space-y-4 overflow-y-auto p-5">
            {!messages.length && !text && (
              <div className="flex h-full flex-col items-center justify-center text-center">
                <div className="gradient-bg flex h-16 w-16 items-center justify-center rounded-3xl text-3xl text-white shadow-glow"><Sparkles size={28} /></div>
                <h3 className="mt-4 text-lg font-bold text-ink">Ask anything about the literature</h3>
                <p className="mt-1 max-w-md text-xs leading-relaxed text-faint">
                  The assistant retrieves relevant papers, builds a grounded context, and answers with
                  numbered citations you can verify.
                </p>
                <div className="mt-6 flex max-w-lg flex-wrap justify-center gap-2">
                  {SUGGESTIONS.map((s) => (
                    <button key={s} onClick={() => submit(s)} className="rounded-full border border-line/15 bg-raised/50 px-3.5 py-1.5 text-xs text-muted transition hover:border-accent/40 hover:text-accent">
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {renderedMessages.map((m, i) =>
              m.role === 'user' ? (
                <div key={i} className="flex justify-end">
                  <div className="max-w-[80%] rounded-2xl rounded-br-md gradient-bg px-4 py-2.5 text-sm text-white shadow-glow">{m.content}</div>
                </div>
              ) : (
                <div key={i} className="flex gap-3">
                  <Avatar name="SciLens" size={30} />
                  <div className="min-w-0 flex-1 space-y-2">
                    <div className="rounded-2xl rounded-tl-md border border-line/10 bg-raised/40 px-4 py-3">
                      {m.streaming && !m.content ? (
                        <div className="flex gap-1 py-1">
                          {[0, 1, 2].map((d) => <span key={d} className="typing-dot h-1.5 w-1.5 rounded-full bg-accent" />)}
                        </div>
                      ) : (
                        <Markdown text={m.content} />
                      )}
                    </div>
                    {!m.streaming && (m.meta || (m as ChatMessage).citations?.length > 0) && (
                      <div className="flex flex-wrap items-center gap-2 px-1 text-[11px]">
                        <Badge tone="good">{(m.meta?.confidence ?? (m as ChatMessage).confidence ?? 0) >= 0.6 ? 'High confidence' : 'Moderate confidence'}</Badge>
                        <Badge tone="neutral">{(m.meta?.model ?? (m as ChatMessage).model) || 'local template'}</Badge>
                        <Badge tone="info">{(m.meta?.latency_ms ?? (m as ChatMessage).latency_ms)}ms</Badge>
                        <span className="text-faint">{(m.meta?.citations ?? (m as ChatMessage).citations ?? []).length} sources</span>
                      </div>
                    )}
                    {!m.streaming && (m.meta?.citations ?? (m as ChatMessage).citations ?? []).length > 0 && (
                      <div className="flex flex-wrap gap-1.5 px-1">
                        {(m.meta?.citations ?? (m as ChatMessage).citations ?? []).map((c: any, ci: number) => (
                          <button
                            key={ci}
                            onClick={() => window.open(`/papers?id=${c.paper_id}`, '_blank')}
                            className="flex max-w-[260px] items-center gap-1.5 rounded-lg border border-line/10 bg-line/5 px-2 py-1 text-left transition hover:border-accent/40"
                          >
                            <FileText size={11} className="shrink-0 text-accent" />
                            <span className="truncate text-[10px] text-muted">{c.title}</span>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ),
            )}
            <div ref={bottomRef} />
          </div>

          {/* Input */}
          <div className="border-t border-line/10 p-3">
            <div className="flex items-end gap-2">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); submit() } }}
                placeholder="Ask about papers, methods, gaps, comparisons…"
                rows={1}
                className="max-h-28 min-h-[44px] flex-1 resize-none rounded-xl border border-line/15 bg-raised/50 px-4 py-3 text-sm text-ink placeholder:text-faint focus:border-accent/50 focus:outline-none focus:ring-2 focus:ring-accent/15"
              />
              {status === 'streaming' ? (
                <Button variant="danger" size="lg" onClick={stop}><X size={15} /> Stop</Button>
              ) : (
                <Button size="lg" onClick={() => submit()} disabled={!input.trim()}><Send size={15} /></Button>
              )}
            </div>
          </div>
        </Card>
      </div>
    </div>
  )
}
