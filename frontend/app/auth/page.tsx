'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { useAuth } from '../context/AuthContext'
import LoginForm from '../components/LoginForm'
import RegisterForm from '../components/RegisterForm'
import Header from '../components/Header'

export default function AuthPage() {
  const [isLogin, setIsLogin] = useState(true)
  const { isAuthenticated } = useAuth()
  const router = useRouter()

  // Redirect if already authenticated
  if (isAuthenticated) {
    router.push('/profile')
  }

  const handleAuthSuccess = () => {
    router.push('/profile')
  }

  return (
    <main>
      <Header 
        title="Slang Master" 
        subtitle="Join our community"
      />

      <div className="container">
        <div style={{
          maxWidth: '500px',
          margin: '60px auto',
          background: 'linear-gradient(135deg, var(--background-secondary) 0%, var(--background-tertiary) 100%)',
          border: '1px solid var(--border)',
          padding: '40px',
          borderRadius: 'var(--radius-lg)',
          boxShadow: 'var(--shadow-xl)'
        }}>
          <h2 style={{
            textAlign: 'center',
            color: 'var(--primary)',
            marginBottom: '32px',
            fontSize: '1.8rem'
          }}>
            {isLogin ? 'Welcome Back' : 'Join Slang Master'}
          </h2>

          {isLogin ? (
            <LoginForm 
              onSuccess={handleAuthSuccess}
              onToggleForm={() => setIsLogin(false)}
            />
          ) : (
            <RegisterForm 
              onSuccess={handleAuthSuccess}
              onToggleForm={() => setIsLogin(true)}
            />
          )}

          <div style={{
            marginTop: '32px',
            paddingTop: '32px',
            borderTop: '1px solid var(--border)',
            textAlign: 'center',
            color: 'var(--text-tertiary)',
            fontSize: '0.9rem'
          }}>
            <p>
              By continuing, you agree to our Terms of Service and Privacy Policy
            </p>
          </div>
        </div>
      </div>
    </main>
  )
}
