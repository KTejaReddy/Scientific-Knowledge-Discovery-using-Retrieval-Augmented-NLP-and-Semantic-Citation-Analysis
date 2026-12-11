/// <reference types="vite/client" />
import axios from 'axios'

export const TOKEN_KEY = 'scilens_token'
export const USER_KEY = 'scilens_user'

export const api = axios.create({ baseURL: '/api/v1' })

const IS_DEMO = import.meta.env.VITE_DEMO_MODE === 'true'
if (IS_DEMO) {
  const demoUser = { id: 1, email: 'admin@scilens.ai', name: 'Demo Researcher', role: 'admin' }
  const demoPapers = [
    { id: 1, title: 'Retrieval-Augmented Generation for Scientific Literature Synthesis', year: 2025, venue: 'ACL', citations: 42, abstract: 'Sample demonstration paper bundled for static GitHub Pages preview.' },
    { id: 2, title: 'Semantic Citation Graph Embeddings for Cross-Domain Discovery', year: 2024, venue: 'EMNLP', citations: 31, abstract: 'Sample demonstration paper illustrating citation graph exploration.' },
  ]
  api.defaults.adapter = async (config) => {
    const url = (config.url || '').split('?')[0]
    let data: unknown = { items: [], total: 0, demo_mode: true }
    if (url.includes('/auth/login')) {
      localStorage.setItem(TOKEN_KEY, 'demo-scilens-token')
      localStorage.setItem(USER_KEY, JSON.stringify(demoUser))
      data = { access_token: 'demo-scilens-token', user: demoUser }
    } else if (url.includes('/auth/me')) {
      localStorage.setItem(TOKEN_KEY, 'demo-scilens-token')
      data = demoUser
    } else if (url.includes('/papers')) {
      data = { items: demoPapers, papers: demoPapers, total: demoPapers.length }
    } else if (url.includes('/topics') || url.includes('/clusters')) {
      data = { items: [{ id: 1, label: 'RAG & NLP', count: 12 }, { id: 2, label: 'Citation Graphs', count: 8 }] }
    } else if (url.includes('/graph') || url.includes('/citations')) {
      data = { nodes: demoPapers.map((p) => ({ id: String(p.id), label: p.title })), edges: [{ source: '1', target: '2' }] }
    } else if (url.includes('/dashboard') || url.includes('/stats') || url.includes('/overview')) {
      data = { papers: 2, citations: 73, topics: 2, demo_mode: true }
    }
    return { data, status: 200, statusText: 'OK', headers: {}, config }
  }
}

api.interceptors.request.use((cfg) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) cfg.headers.Authorization = `Bearer ${token}`
  return cfg
})

api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (err.response?.status === 401 && !location.pathname.startsWith('/login')) {
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem(USER_KEY)
      location.href = '/login'
    }
    return Promise.reject(err)
  },
)

export async function get<T>(url: string, params?: Record<string, unknown>): Promise<T> {
  return (await api.get<T>(url, { params })).data
}

export async function post<T>(url: string, body?: unknown): Promise<T> {
  return (await api.post<T>(url, body)).data
}

export async function put<T>(url: string, body?: unknown): Promise<T> {
  return (await api.put<T>(url, body)).data
}

export async function del<T>(url: string): Promise<T> {
  return (await api.delete<T>(url)).data
}

export async function upload<T>(url: string, formData: FormData): Promise<T> {
  return (await api.post<T>(url, formData, { headers: { 'Content-Type': 'multipart/form-data' } })).data
}

export function apiErrorMessage(err: unknown): string {
  const anyErr = err as { response?: { data?: { detail?: string } }; message?: string }
  return anyErr?.response?.data?.detail || anyErr?.message || 'Something went wrong'
}
