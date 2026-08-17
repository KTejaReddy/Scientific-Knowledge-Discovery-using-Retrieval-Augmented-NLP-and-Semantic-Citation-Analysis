import { createContext, useContext, useMemo, useState, type ReactNode } from 'react'
import { useNavigate } from 'react-router-dom'
import { TOKEN_KEY, USER_KEY, api, post } from '@/lib/api'
import type { User } from '@/lib/types'

interface AuthState {
  user: User | null
  token: string | null
  login: (email: string, password: string) => Promise<void>
  register: (data: { email: string; password: string; full_name: string; role: string }) => Promise<void>
  logout: () => void
  refresh: () => Promise<void>
}

const AuthContext = createContext<AuthState>({
  user: null, token: null,
  login: async () => {}, register: async () => {}, logout: () => {}, refresh: async () => {},
})

export const useAuth = () => useContext(AuthContext)

function storedUser(): User | null {
  try {
    const raw = localStorage.getItem(USER_KEY)
    return raw ? (JSON.parse(raw) as User) : null
  } catch {
    return null
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(storedUser())
  const [token, setToken] = useState<string | null>(localStorage.getItem(TOKEN_KEY))
  const navigate = useNavigate()

  const value = useMemo<AuthState>(() => ({
    user,
    token,
    async login(email, password) {
      const res = await post<{ access_token: string; user: User }>('/auth/login', { email, password })
      localStorage.setItem(TOKEN_KEY, res.access_token)
      localStorage.setItem(USER_KEY, JSON.stringify(res.user))
      setToken(res.access_token)
      setUser(res.user)
      navigate('/')
    },
    async register(data) {
      const res = await post<{ access_token: string; user: User }>('/auth/register', data)
      localStorage.setItem(TOKEN_KEY, res.access_token)
      localStorage.setItem(USER_KEY, JSON.stringify(res.user))
      setToken(res.access_token)
      setUser(res.user)
      navigate('/')
    },
    logout() {
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem(USER_KEY)
      setToken(null)
      setUser(null)
      navigate('/login')
    },
    async refresh() {
      try {
        const me = await api.get<User>('/auth/me')
        setUser(me.data)
        localStorage.setItem(USER_KEY, JSON.stringify(me.data))
      } catch { /* ignore */ }
    },
  }), [user, token, navigate])

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function RequireAuth({ children, roles }: { children: ReactNode; roles?: string[] }) {
  const { user } = useAuth()
  if (!user) return null // redirected by interceptor / login route guard
  if (roles && !roles.includes(user.role) && user.role !== 'admin') {
    return (
      <div className="flex h-full items-center justify-center">
        <div className="card max-w-md p-8 text-center">
          <div className="text-4xl">🔒</div>
          <h2 className="mt-3 text-lg font-bold">Access restricted</h2>
          <p className="mt-2 text-sm text-muted">
            Your role ({user.role_display}) does not have permission to view this module.
          </p>
        </div>
      </div>
    )
  }
  return <>{children}</>
}
