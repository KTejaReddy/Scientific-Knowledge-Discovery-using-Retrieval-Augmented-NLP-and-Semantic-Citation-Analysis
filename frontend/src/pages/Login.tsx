import { useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useAuth } from '@/lib/auth'
import { apiErrorMessage } from '@/lib/api'
import { Button, Input, Select, Field } from '@/components/ui'
import { useToast } from '@/lib/toast'

const loginSchema = z.object({ email: z.string().email(), password: z.string().min(6) })
const registerSchema = z.object({
  email: z.string().email(),
  password: z.string().min(6, 'At least 6 characters'),
  full_name: z.string().min(2, 'Enter your full name'),
  role: z.string(),
})

export function LoginPage() {
  const { login } = useAuth()
  const { toast } = { toast: useToast().push }
  const [loading, setLoading] = useState(false)
  const { register, handleSubmit, formState: { errors } } = useForm<z.infer<typeof loginSchema>>({ resolver: zodResolver(loginSchema) })

  const onSubmit = async (data: z.infer<typeof loginSchema>) => {
    setLoading(true)
    try {
      await login(data.email, data.password)
    } catch (err) {
      toast('error', 'Sign in failed', apiErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <AuthLayout title="Welcome back" subtitle="Sign in to your research intelligence workspace">
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <Field label="Email">
          <Input type="email" placeholder="you@university.edu" {...register('email')} />
          {errors.email && <span className="mt-1 block text-[11px] text-bad">{errors.email.message}</span>}
        </Field>
        <Field label="Password">
          <Input type="password" placeholder="••••••••" {...register('password')} />
          {errors.password && <span className="mt-1 block text-[11px] text-bad">{errors.password.message}</span>}
        </Field>
        <Button type="submit" loading={loading} className="w-full" size="lg">Sign in</Button>
      </form>
      <p className="mt-6 text-center text-xs text-faint">
        Demo credentials — admin@scilens.ai / admin123
        <br />
        New here? <Link to="/register" className="text-accent hover:underline">Create an account</Link>
      </p>
    </AuthLayout>
  )
}

export function RegisterPage() {
  const { register: registerUser } = useAuth()
  const toast = useToast().push
  const [loading, setLoading] = useState(false)
  const { register, handleSubmit, formState: { errors } } = useForm<z.infer<typeof registerSchema>>({ resolver: zodResolver(registerSchema) })

  const onSubmit = async (data: z.infer<typeof registerSchema>) => {
    setLoading(true)
    try {
      await registerUser(data)
    } catch (err) {
      toast('error', 'Registration failed', apiErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <AuthLayout title="Create your account" subtitle="Join the platform — roles map to permissions & AI limits">
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <Field label="Full name">
          <Input placeholder="Dr. Ada Lovelace" {...register('full_name')} />
          {errors.full_name && <span className="mt-1 block text-[11px] text-bad">{errors.full_name.message}</span>}
        </Field>
        <Field label="Email">
          <Input type="email" placeholder="you@university.edu" {...register('email')} />
          {errors.email && <span className="mt-1 block text-[11px] text-bad">{errors.email.message}</span>}
        </Field>
        <Field label="Password">
          <Input type="password" placeholder="Min 6 characters" {...register('password')} />
          {errors.password && <span className="mt-1 block text-[11px] text-bad">{errors.password.message}</span>}
        </Field>
        <Field label="Role">
          <Select {...register('role')}>
            <option value="researcher">Researcher</option>
            <option value="professor">Professor</option>
            <option value="student">Student</option>
            <option value="reviewer">Reviewer</option>
          </Select>
        </Field>
        <Button type="submit" loading={loading} className="w-full" size="lg">Create account</Button>
      </form>
      <p className="mt-6 text-center text-xs text-faint">
        Already registered? <Link to="/login" className="text-accent hover:underline">Sign in</Link>
      </p>
    </AuthLayout>
  )
}

function AuthLayout({ title, subtitle, children }: { title: string; subtitle: string; children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen items-center justify-center p-6">
      <motion.div initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} className="w-full max-w-md">
        <div className="mb-8 flex flex-col items-center text-center">
          <div className="gradient-bg flex h-14 w-14 items-center justify-center rounded-2xl text-2xl font-black text-white shadow-glow">S</div>
          <h1 className="mt-4 text-2xl font-bold tracking-tight text-ink">SciLens</h1>
          <p className="mt-1 text-sm text-faint">Scientific Knowledge Discovery with RAG & Semantic Citation Analysis</p>
        </div>
        <div className="glass rounded-2xl p-8 shadow-card">
          <h2 className="text-lg font-bold text-ink">{title}</h2>
          <p className="mb-6 mt-1 text-sm text-faint">{subtitle}</p>
          {children}
        </div>
      </motion.div>
    </div>
  )
}
