import { Link } from 'react-router-dom'
import { Button } from '@/components/ui'

export default function NotFound() {
  return (
    <div className="flex h-screen flex-col items-center justify-center p-6 text-center">
      <div className="font-mono text-7xl font-black tracking-tight">
        <span className="gradient-text">404</span>
      </div>
      <h1 className="mt-3 text-xl font-bold text-ink">Page not found</h1>
      <p className="mt-2 max-w-sm text-sm text-faint">
        The page you're looking for doesn't exist in this research intelligence platform.
      </p>
      <Link to="/" className="mt-6">
        <Button>Back to Dashboard</Button>
      </Link>
    </div>
  )
}
