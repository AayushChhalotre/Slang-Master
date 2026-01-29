'use client'

import { useRouter } from 'next/navigation'
import { useAuth } from '../context/AuthContext'
import Header from '../components/Header'
import LoadingSpinner from '../components/LoadingSpinner'

export default function ProfilePage() {
  const { user, isAuthenticated, isLoading, logout } = useAuth()
  const router = useRouter()

  // Redirect if not authenticated
  if (!isLoading && !isAuthenticated) {
    router.push('/auth')
    return null
  }

  if (isLoading) {
    return <LoadingSpinner message="Loading profile..." />
  }

  const handleLogout = () => {
    logout()
    router.push('/')
  }

  const isPremium = user?.is_premium
  const premiumExpiresAt = user?.premium_expires_at ? new Date(user.premium_expires_at) : null
  const isPremiumExpired = premiumExpiresAt && premiumExpiresAt < new Date()

  return (
    <main>
      <Header 
        title="Profile" 
        subtitle="Manage your account"
      />

      <div className="container">
        <div style={{
          maxWidth: '800px',
          margin: '0 auto'
        }}>
          {/* Profile Card */}
          <div style={{
            background: 'linear-gradient(135deg, var(--background-secondary) 0%, var(--background-tertiary) 100%)',
            border: '1px solid var(--border)',
            borderRadius: 'var(--radius-lg)',
            padding: '32px',
            marginBottom: '32px',
            boxShadow: 'var(--shadow-lg)'
          }}>
            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'flex-start',
              marginBottom: '24px'
            }}>
              <div>
                <h2 style={{
                  color: 'var(--primary)',
                  marginBottom: '8px',
                  fontSize: '1.8rem'
                }}>
                  {user?.username}
                </h2>
                <p style={{ color: 'var(--text-secondary)' }}>
                  {user?.email}
                </p>
              </div>
              {isPremium && !isPremiumExpired && (
                <div style={{
                  background: 'linear-gradient(135deg, var(--primary), var(--accent))',
                  color: 'white',
                  padding: '8px 16px',
                  borderRadius: 'var(--radius-md)',
                  fontSize: '0.9rem',
                  fontWeight: '600'
                }}>
                  Premium
                </div>
              )}
            </div>

            {/* User Stats */}
            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
              gap: '16px',
              marginBottom: '32px',
              paddingBottom: '32px',
              borderBottom: '1px solid var(--border)'
            }}>
              <div>
                <p style={{ color: 'var(--text-tertiary)', fontSize: '0.9rem', marginBottom: '4px' }}>
                  Account Status
                </p>
                <p style={{ color: 'var(--text-primary)', fontSize: '1.2rem', fontWeight: '600' }}>
                  {isPremium && !isPremiumExpired ? 'Premium' : 'Free'}
                </p>
              </div>
              <div>
                <p style={{ color: 'var(--text-tertiary)', fontSize: '0.9rem', marginBottom: '4px' }}>
                  Member Since
                </p>
                <p style={{ color: 'var(--text-primary)', fontSize: '1.2rem', fontWeight: '600' }}>
                  2024
                </p>
              </div>
            </div>

            {/* Premium Info */}
            {isPremium && !isPremiumExpired && premiumExpiresAt && (
              <div style={{
                background: 'rgba(0, 217, 255, 0.1)',
                border: '1px solid var(--accent)',
                borderRadius: 'var(--radius-md)',
                padding: '16px',
                marginBottom: '24px'
              }}>
                <p style={{ color: 'var(--accent)', marginBottom: '4px' }}>
                  Premium expires on {premiumExpiresAt.toLocaleDateString()}
                </p>
              </div>
            )}

            {isPremiumExpired && (
              <div style={{
                background: 'rgba(255, 68, 68, 0.1)',
                border: '1px solid var(--error)',
                borderRadius: 'var(--radius-md)',
                padding: '16px',
                marginBottom: '24px'
              }}>
                <p style={{ color: 'var(--error)', marginBottom: '8px' }}>
                  Your premium subscription has expired
                </p>
                <button style={{
                  background: 'var(--primary)',
                  color: 'white',
                  border: 'none',
                  padding: '8px 16px',
                  borderRadius: 'var(--radius-md)',
                  cursor: 'pointer',
                  fontSize: '0.9rem',
                  transition: 'var(--transition)'
                }}>
                  Renew Premium
                </button>
              </div>
            )}

            {!isPremium && (
              <div style={{
                background: 'linear-gradient(135deg, var(--primary), var(--accent))',
                borderRadius: 'var(--radius-md)',
                padding: '20px',
                marginBottom: '24px',
                color: 'white'
              }}>
                <h3 style={{ marginBottom: '8px', fontSize: '1.1rem' }}>
                  Upgrade to Premium
                </h3>
                <p style={{ marginBottom: '16px', opacity: 0.9 }}>
                  Get unlimited access to advanced slang discovery, analytics, and personalized recommendations.
                </p>
                <button style={{
                  background: 'white',
                  color: 'var(--primary)',
                  border: 'none',
                  padding: '8px 24px',
                  borderRadius: 'var(--radius-md)',
                  cursor: 'pointer',
                  fontWeight: '600',
                  transition: 'var(--transition)'
                }}>
                  Learn More
                </button>
              </div>
            )}

            {/* Logout Button */}
            <button
              onClick={handleLogout}
              style={{
                width: '100%',
                padding: '12px',
                background: 'transparent',
                border: '2px solid var(--error)',
                color: 'var(--error)',
                borderRadius: 'var(--radius-md)',
                cursor: 'pointer',
                fontSize: '1rem',
                fontWeight: '600',
                transition: 'var(--transition)'
              }}
              onMouseEnter={(e) => {
                (e.currentTarget as HTMLElement).style.background = 'rgba(255, 68, 68, 0.1)'
              }}
              onMouseLeave={(e) => {
                (e.currentTarget as HTMLElement).style.background = 'transparent'
              }}
            >
              Logout
            </button>
          </div>

          {/* Account Settings */}
          <div style={{
            background: 'linear-gradient(135deg, var(--background-secondary) 0%, var(--background-tertiary) 100%)',
            border: '1px solid var(--border)',
            borderRadius: 'var(--radius-lg)',
            padding: '32px',
            boxShadow: 'var(--shadow-lg)'
          }}>
            <h3 style={{
              color: 'var(--primary)',
              marginBottom: '24px',
              fontSize: '1.3rem'
            }}>
              Account Settings
            </h3>

            <div style={{
              display: 'flex',
              flexDirection: 'column',
              gap: '16px'
            }}>
              <button style={{
                padding: '12px 16px',
                background: 'transparent',
                border: '1px solid var(--border)',
                color: 'var(--text-primary)',
                borderRadius: 'var(--radius-md)',
                cursor: 'pointer',
                textAlign: 'left',
                transition: 'var(--transition)'
              }}
              onMouseEnter={(e) => {
                (e.currentTarget as HTMLElement).style.borderColor = 'var(--primary)'
                (e.currentTarget as HTMLElement).style.background = 'var(--surface)'
              }}
              onMouseLeave={(e) => {
                (e.currentTarget as HTMLElement).style.borderColor = 'var(--border)'
                (e.currentTarget as HTMLElement).style.background = 'transparent'
              }}>
                Change Password
              </button>

              <button style={{
                padding: '12px 16px',
                background: 'transparent',
                border: '1px solid var(--border)',
                color: 'var(--text-primary)',
                borderRadius: 'var(--radius-md)',
                cursor: 'pointer',
                textAlign: 'left',
                transition: 'var(--transition)'
              }}
              onMouseEnter={(e) => {
                (e.currentTarget as HTMLElement).style.borderColor = 'var(--primary)'
                (e.currentTarget as HTMLElement).style.background = 'var(--surface)'
              }}
              onMouseLeave={(e) => {
                (e.currentTarget as HTMLElement).style.borderColor = 'var(--border)'
                (e.currentTarget as HTMLElement).style.background = 'transparent'
              }}>
                Preferences
              </button>

              <button style={{
                padding: '12px 16px',
                background: 'transparent',
                border: '1px solid var(--border)',
                color: 'var(--text-primary)',
                borderRadius: 'var(--radius-md)',
                cursor: 'pointer',
                textAlign: 'left',
                transition: 'var(--transition)'
              }}
              onMouseEnter={(e) => {
                (e.currentTarget as HTMLElement).style.borderColor = 'var(--primary)'
                (e.currentTarget as HTMLElement).style.background = 'var(--surface)'
              }}
              onMouseLeave={(e) => {
                (e.currentTarget as HTMLElement).style.borderColor = 'var(--border)'
                (e.currentTarget as HTMLElement).style.background = 'transparent'
              }}>
                Privacy & Security
              </button>
            </div>
          </div>
        </div>
      </div>
    </main>
  )
}
