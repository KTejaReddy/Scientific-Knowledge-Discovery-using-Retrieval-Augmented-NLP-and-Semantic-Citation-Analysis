import axios from 'axios'

export const TOKEN_KEY = 'scilens_token'
export const USER_KEY = 'scilens_user'

export const api = axios.create({ baseURL: '/api/v1' })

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
