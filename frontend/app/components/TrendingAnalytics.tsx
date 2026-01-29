'use client'

import { useEffect, useState } from 'react'
import axios from 'axios'

interface TrendingData {
  trending_terms: any[]
  trending_songs: any[]
  period_days: number
}

interface TrendingAnalyticsProps {
  onTermClick?: (word: string) => void
  onSongClick?: (songId: number) => void
}

export default function TrendingAnalytics({ onTermClick, onSongClick }: TrendingAnalyticsProps) {
  const [data, setData] = useState<TrendingData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchTrendingData()
  }, [])

  const fetchTrendingData = async () => {
    try {
      const response = await axios.get(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/analytics/trending`
      )
      setData(response.data)
    } catch (err) {
      console.error('[v0] Error fetching trending analytics:', err)
      setError('Failed to load trending data')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '60px 40px', color: 'var(--text-secondary)' }}>
        Loading trending analytics...
      </div>
    )
  }

  if (error) {
    return (
      <div style={{
        padding: '16px',
        background: 'rgba(255, 68, 68, 0.1)',
        border: '1px solid var(--error)',
        borderRadius: 'var(--radius-md)',
        color: 'var(--error)'
      }}>
        {error}
      </div>
    )
  }

  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '32px' }}>
      {/* Trending Terms */}
      <section>
        <h3 style={{
          color: 'var(--primary)',
          marginBottom: '20px',
          fontSize: '1.3rem',
          fontWeight: '700'
        }}>
          Trending Slang Terms
        </h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {data?.trending_terms.slice(0, 10).map((term, index) => (
            <div
              key={term.id}
              onClick={() => onTermClick?.(term.word)}
              style={{
                padding: '12px',
                background: 'var(--background-tertiary)',
                border: '1px solid var(--border)',
                borderRadius: 'var(--radius-md)',
                cursor: 'pointer',
                transition: 'var(--transition)',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center'
              }}
              onMouseEnter={(e) => {
                (e.currentTarget as HTMLElement).style.borderColor = 'var(--primary)'
                (e.currentTarget as HTMLElement).style.background = 'var(--surface)'
              }}
              onMouseLeave={(e) => {
                (e.currentTarget as HTMLElement).style.borderColor = 'var(--border)'
                (e.currentTarget as HTMLElement).style.background = 'var(--background-tertiary)'
              }}
            >
              <div>
                <div style={{ 
                  fontSize: '0.9rem',
                  color: 'var(--text-tertiary)',
                  marginBottom: '4px'
                }}>
                  #{index + 1}
                </div>
                <p style={{ 
                  color: 'var(--primary)', 
                  fontWeight: '600',
                  fontSize: '1.1rem'
                }}>
                  {term.word}
                </p>
              </div>
              <div style={{
                background: 'linear-gradient(135deg, var(--primary), var(--accent))',
                color: 'white',
                padding: '4px 12px',
                borderRadius: 'var(--radius-sm)',
                fontSize: '0.85rem',
                fontWeight: '600'
              }}>
                {term.usage_count} uses
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Trending Songs */}
      <section>
        <h3 style={{
          color: 'var(--primary)',
          marginBottom: '20px',
          fontSize: '1.3rem',
          fontWeight: '700'
        }}>
          Trending Songs
        </h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {data?.trending_songs.slice(0, 10).map((song) => (
            <div
              key={song.id}
              onClick={() => onSongClick?.(song.id)}
              style={{
                padding: '12px',
                background: 'var(--background-tertiary)',
                border: '1px solid var(--border)',
                borderRadius: 'var(--radius-md)',
                cursor: 'pointer',
                transition: 'var(--transition)'
              }}
              onMouseEnter={(e) => {
                (e.currentTarget as HTMLElement).style.borderColor = 'var(--accent)'
                (e.currentTarget as HTMLElement).style.background = 'var(--surface)'
              }}
              onMouseLeave={(e) => {
                (e.currentTarget as HTMLElement).style.borderColor = 'var(--border)'
                (e.currentTarget as HTMLElement).style.background = 'var(--background-tertiary)'
              }}
            >
              <p style={{ color: 'var(--primary)', fontWeight: '600', marginBottom: '4px' }}>
                {song.title}
              </p>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                {song.artist}
              </p>
              {song.genre && (
                <p style={{ color: 'var(--text-tertiary)', fontSize: '0.85rem', marginTop: '6px' }}>
                  {song.genre}
                </p>
              )}
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}
