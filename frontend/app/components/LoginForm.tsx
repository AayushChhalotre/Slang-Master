'use client'

import { useState } from 'react'
import { useAuth } from '../context/AuthContext'

interface LoginFormProps {
  onSuccess?: () => void
  onToggleForm?: () => void
}

export default function LoginForm({ onSuccess, onToggleForm }: LoginFormProps) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const { login } = useAuth()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)
    setLoading(true)

    try {
      await login(email, password)
      setEmail('')
      setPassword('')
      onSuccess?.()
    } catch (err: any) {
      setError(err.message || 'Login failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div>
        <label style={{
          display: 'block',
          marginBottom: '8px',
          color: 'var(--text-primary)',
          fontWeight: '500'
        }}>
          Email
        </label>
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          style={{
            width: '100%',
            padding: '12px',
            background: 'var(--background-tertiary)',
            border: '1px solid var(--border)',
            borderRadius: 'var(--radius-md)',
            color: 'var(--text-primary)',
            fontSize: '1rem',
            transition: 'var(--transition)'
          }}
          onFocus={(e) => {
            (e.target as HTMLElement).style.borderColor = 'var(--primary)'
          }}
          onBlur={(e) => {
            (e.target as HTMLElement).style.borderColor = 'var(--border)'
          }}
          disabled={loading}
        />
      </div>

      <div>
        <label style={{
          display: 'block',
          marginBottom: '8px',
          color: 'var(--text-primary)',
          fontWeight: '500'
        }}>
          Password
        </label>
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          style={{
            width: '100%',
            padding: '12px',
            background: 'var(--background-tertiary)',
            border: '1px solid var(--border)',
            borderRadius: 'var(--radius-md)',
            color: 'var(--text-primary)',
            fontSize: '1rem',
            transition: 'var(--transition)'
          }}
          onFocus={(e) => {
            (e.target as HTMLElement).style.borderColor = 'var(--primary)'
          }}
          onBlur={(e) => {
            (e.target as HTMLElement).style.borderColor = 'var(--border)'
          }}
          disabled={loading}
        />
      </div>

      {error && (
        <div style={{
          padding: '12px',
          background: 'rgba(255, 68, 68, 0.1)',
          border: '1px solid var(--error)',
          borderRadius: 'var(--radius-md)',
          color: 'var(--error)',
          fontSize: '0.9rem'
        }}>
          {error}
        </div>
      )}

      <button
        type="submit"
        disabled={loading}
        style={{
          padding: '12px 24px',
          background: loading ? 'var(--primary-dark)' : 'var(--primary)',
          color: 'white',
          border: 'none',
          borderRadius: 'var(--radius-md)',
          fontSize: '1rem',
          fontWeight: '600',
          cursor: loading ? 'not-allowed' : 'pointer',
          transition: 'var(--transition)',
          opacity: loading ? 0.7 : 1
        }}
        onMouseEnter={(e) => {
          if (!loading) (e.currentTarget as HTMLElement).style.background = 'var(--primary-dark)'
        }}
        onMouseLeave={(e) => {
          if (!loading) (e.currentTarget as HTMLElement).style.background = 'var(--primary)'
        }}
      >
        {loading ? 'Logging in...' : 'Login'}
      </button>

      {onToggleForm && (
        <p style={{ textAlign: 'center', color: 'var(--text-secondary)', marginTop: '8px' }}>
          Don't have an account?{' '}
          <button
            type="button"
            onClick={onToggleForm}
            style={{
              background: 'none',
              border: 'none',
              color: 'var(--primary)',
              cursor: 'pointer',
              textDecoration: 'underline',
              fontWeight: '600'
            }}
          >
            Sign up
          </button>
        </p>
      )}
    </form>
  )
}
