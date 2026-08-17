import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { CheckCircle2, AlertTriangle, Info, X, XCircle } from 'lucide-react'

type ToastKind = 'success' | 'error' | 'info' | 'warning'
interface Toast { id: number; kind: ToastKind; title: string; message?: string }

const ToastContext = createContext<{ push: (kind: ToastKind, title: string, message?: string) => void }>({ push: () => {} })

export const useToast = () => useContext(ToastContext)

let toastId = 0

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([])

  const push = useCallback((kind: ToastKind, title: string, message?: string) => {
    const id = ++toastId
    setToasts((prev) => [...prev, { id, kind, title, message }])
    setTimeout(() => setToasts((prev) => prev.filter((t) => t.id !== id)), 4200)
  }, [])

  const value = useMemo(() => ({ push }), [push])

  const icons = {
    success: <CheckCircle2 size={18} className="text-good" />,
    error: <XCircle size={18} className="text-bad" />,
    warning: <AlertTriangle size={18} className="text-warn" />,
    info: <Info size={18} className="text-info" />,
  }

  return (
    <ToastContext.Provider value={value}>
      {children}
      <div className="fixed bottom-5 right-5 z-[100] flex w-[360px] max-w-[92vw] flex-col gap-2">
        <AnimatePresence>
          {toasts.map((t) => (
            <motion.div
              key={t.id}
              initial={{ opacity: 0, y: 16, scale: 0.96 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, x: 60 }}
              className="glass flex items-start gap-3 rounded-xl px-4 py-3 shadow-card"
            >
              <div className="mt-0.5 shrink-0">{icons[t.kind]}</div>
              <div className="min-w-0 flex-1">
                <div className="text-sm font-semibold text-ink">{t.title}</div>
                {t.message && <div className="mt-0.5 text-xs leading-relaxed text-muted">{t.message}</div>}
              </div>
              <button
                className="text-faint transition hover:text-ink"
                onClick={() => setToasts((prev) => prev.filter((x) => x.id !== t.id))}
              >
                <X size={14} />
              </button>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </ToastContext.Provider>
  )
}
