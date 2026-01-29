'use client'

import Link from 'next/link'
import { useAuth } from '../context/AuthContext'
import Header from '../components/Header'

const TIERS = [
  {
    name: 'Free',
    price: '0',
    period: 'forever',
    description: 'Get started with Slang Master',
    features: [
      'Search slang terms',
      'View trending content',
      'Basic analytics',
      'Save up to 50 favorites',
      'Access to public collections'
    ],
    cta: 'Get Started',
    highlighted: false
  },
  {
    name: 'Pro',
    price: '9.99',
    period: 'monthly',
    description: 'For serious slang learners',
    features: [
      'All Free features',
      'Unlimited favorites',
      'Advanced search filters',
      'Export collections',
      'Personalized recommendations',
      'Early access to new features',
      'Ad-free experience'
    ],
    cta: 'Upgrade to Pro',
    highlighted: true
  },
  {
    name: 'Premium',
    price: '24.99',
    period: 'monthly',
    description: 'For educators and professionals',
    features: [
      'All Pro features',
      'Team collaboration',
      'Custom collections',
      'Bulk export (CSV/JSON)',
      'API access',
      'Priority support',
      'Custom branding',
      'Usage analytics'
    ],
    cta: 'Upgrade to Premium',
    highlighted: false
  }
]

export default function PricingPage() {
  const { isAuthenticated, user } = useAuth()

  const handleSubscribe = (tierName: string) => {
    if (!isAuthenticated) {
      // Redirect to auth
      window.location.href = '/auth'
      return
    }

    if (tierName === 'Free') {
      // Already on free
      return
    }

    // TODO: Integrate with Stripe
    alert(`Redirecting to ${tierName} subscription checkout...`)
  }

  return (
    <main>
      <Header 
        title="Pricing" 
        subtitle="Choose the perfect plan for you"
      />

      <div className="container">
        {/* Pricing Grid */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
          gap: '32px',
          marginBottom: '60px'
        }}>
          {TIERS.map((tier) => (
            <div
              key={tier.name}
              style={{
                background: tier.highlighted 
                  ? 'linear-gradient(135deg, var(--primary), var(--accent))'
                  : 'linear-gradient(135deg, var(--background-secondary) 0%, var(--background-tertiary) 100%)',
                border: tier.highlighted ? 'none' : '1px solid var(--border)',
                borderRadius: 'var(--radius-lg)',
                padding: '32px',
                display: 'flex',
                flexDirection: 'column',
                position: 'relative',
                overflow: 'hidden',
                boxShadow: tier.highlighted ? 'var(--shadow-xl)' : 'var(--shadow-md)',
                transition: 'var(--transition)',
                transform: tier.highlighted ? 'scale(1.02)' : 'scale(1)'
              }}
              onMouseEnter={(e) => {
                if (!tier.highlighted) {
                  (e.currentTarget as HTMLElement).style.transform = 'translateY(-4px)'
                  (e.currentTarget as HTMLElement).style.boxShadow = 'var(--shadow-lg)'
                }
              }}
              onMouseLeave={(e) => {
                if (!tier.highlighted) {
                  (e.currentTarget as HTMLElement).style.transform = 'translateY(0)'
                  (e.currentTarget as HTMLElement).style.boxShadow = 'var(--shadow-md)'
                }
              }}
            >
              {tier.highlighted && (
                <div style={{
                  position: 'absolute',
                  top: '16px',
                  right: '-32px',
                  background: 'white',
                  color: 'var(--primary)',
                  padding: '4px 40px',
                  transform: 'rotate(45deg)',
                  fontSize: '0.85rem',
                  fontWeight: '700'
                }}>
                  POPULAR
                </div>
              )}

              <h3 style={{
                fontSize: '1.5rem',
                fontWeight: '700',
                marginBottom: '8px',
                color: tier.highlighted ? 'white' : 'var(--primary)'
              }}>
                {tier.name}
              </h3>

              <p style={{
                color: tier.highlighted ? 'rgba(255, 255, 255, 0.9)' : 'var(--text-secondary)',
                marginBottom: '24px',
                fontSize: '0.95rem'
              }}>
                {tier.description}
              </p>

              <div style={{
                marginBottom: '24px',
                paddingBottom: '24px',
                borderBottom: tier.highlighted ? '1px solid rgba(255, 255, 255, 0.2)' : '1px solid var(--border)'
              }}>
                <div style={{
                  fontSize: '2.5rem',
                  fontWeight: '700',
                  color: tier.highlighted ? 'white' : 'var(--primary)',
                  marginBottom: '4px'
                }}>
                  ${tier.price}
                </div>
                <p style={{
                  color: tier.highlighted ? 'rgba(255, 255, 255, 0.8)' : 'var(--text-tertiary)',
                  fontSize: '0.9rem'
                }}>
                  {tier.period === 'forever' ? 'forever' : `per ${tier.period}`}
                </p>
              </div>

              <ul style={{
                flex: 1,
                marginBottom: '24px',
                display: 'flex',
                flexDirection: 'column',
                gap: '12px'
              }}>
                {tier.features.map((feature, idx) => (
                  <li
                    key={idx}
                    style={{
                      display: 'flex',
                      alignItems: 'flex-start',
                      gap: '12px',
                      color: tier.highlighted ? 'rgba(255, 255, 255, 0.95)' : 'var(--text-secondary)',
                      fontSize: '0.95rem'
                    }}
                  >
                    <span style={{
                      color: tier.highlighted ? 'white' : 'var(--accent)',
                      fontWeight: '700',
                      marginTop: '2px'
                    }}>
                      ✓
                    </span>
                    {feature}
                  </li>
                ))}
              </ul>

              <button
                onClick={() => handleSubscribe(tier.name)}
                style={{
                  padding: '12px 24px',
                  background: tier.highlighted ? 'white' : 'var(--primary)',
                  color: tier.highlighted ? 'var(--primary)' : 'white',
                  border: 'none',
                  borderRadius: 'var(--radius-md)',
                  fontSize: '1rem',
                  fontWeight: '600',
                  cursor: 'pointer',
                  transition: 'var(--transition)',
                  opacity: user?.is_premium && tier.name !== 'Free' ? 0.6 : 1,
                  pointerEvents: user?.is_premium && tier.name !== 'Free' ? 'none' : 'auto'
                }}
                onMouseEnter={(e) => {
                  if (!(user?.is_premium && tier.name !== 'Free')) {
                    (e.currentTarget as HTMLElement).style.opacity = '0.9'
                  }
                }}
                onMouseLeave={(e) => {
                  if (!(user?.is_premium && tier.name !== 'Free')) {
                    (e.currentTarget as HTMLElement).style.opacity = '1'
                  }
                }}
              >
                {user?.is_premium && tier.name !== 'Free' ? 'Current Plan' : tier.cta}
              </button>
            </div>
          ))}
        </div>

        {/* FAQ Section */}
        <section style={{
          background: 'var(--background-secondary)',
          border: '1px solid var(--border)',
          borderRadius: 'var(--radius-lg)',
          padding: '40px',
          marginBottom: '60px'
        }}>
          <h2 style={{
            color: 'var(--primary)',
            marginBottom: '32px',
            fontSize: '1.8rem'
          }}>
            Frequently Asked Questions
          </h2>

          <div style={{
            display: 'grid',
            gap: '24px'
          }}>
            {[
              {
                q: 'Can I cancel my subscription anytime?',
                a: 'Yes, you can cancel your subscription at any time with no questions asked. Your access continues until the end of your billing period.'
              },
              {
                q: 'What payment methods do you accept?',
                a: 'We accept all major credit cards (Visa, Mastercard, American Express) and digital wallets through Stripe.'
              },
              {
                q: 'Is there a free trial?',
                a: 'Our Free tier gives you everything you need to get started. Upgrade anytime if you want premium features.'
              },
              {
                q: 'Can I upgrade or downgrade my plan?',
                a: 'Yes, you can change your plan at any time. Changes take effect on your next billing cycle.'
              }
            ].map((faq, idx) => (
              <div key={idx}>
                <h3 style={{
                  color: 'var(--primary)',
                  marginBottom: '8px',
                  fontSize: '1.1rem'
                }}>
                  {faq.q}
                </h3>
                <p style={{
                  color: 'var(--text-secondary)',
                  lineHeight: '1.6'
                }}>
                  {faq.a}
                </p>
              </div>
            ))}
          </div>
        </section>

        {/* CTA */}
        {!isAuthenticated && (
          <div style={{
            textAlign: 'center',
            padding: '40px',
            background: 'linear-gradient(135deg, var(--primary), var(--accent))',
            borderRadius: 'var(--radius-lg)',
            color: 'white'
          }}>
            <h2 style={{ marginBottom: '16px' }}>Ready to enhance your slang learning?</h2>
            <p style={{ marginBottom: '24px', opacity: 0.95 }}>
              Sign up today and start exploring hip-hop slang like never before
            </p>
            <Link href="/auth" style={{
              background: 'white',
              color: 'var(--primary)',
              padding: '12px 32px',
              borderRadius: 'var(--radius-md)',
              textDecoration: 'none',
              fontWeight: '600',
              display: 'inline-block',
              transition: 'var(--transition)'
            }}>
              Sign Up Now
            </Link>
          </div>
        )}
      </div>
    </main>
  )
}
