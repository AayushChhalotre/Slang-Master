'use client'

import React from 'react'

interface SlangTerm {
  id: number
  word: string
  definition: string
  lyric_excerpt?: string
}

interface SongDetailsProps {
  title: string
  artist: string
  genre?: string
  lyrics?: string
  url?: string
  slang_terms?: SlangTerm[]
  onSlangClick?: (word: string) => void
}

export default function SongDetails({
  title,
  artist,
  genre,
  lyrics,
  url,
  slang_terms = [],
  onSlangClick
}: SongDetailsProps) {
  return (
    <div>
      <div style={{ marginBottom: '24px' }}>
        <h2 style={{ color: 'var(--primary)', marginBottom: '8px' }}>{title}</h2>
        <p style={{ color: 'var(--text-secondary)', fontSize: '1.1rem' }}>
          by <strong>{artist}</strong>
        </p>
        {genre && (
          <p style={{ color: 'var(--text-tertiary)', marginTop: '8px' }}>
            Genre: {genre}
          </p>
        )}
      </div>

      {url && (
        <a 
          href={url} 
          target="_blank" 
          rel="noopener noreferrer"
          style={{
            display: 'inline-block',
            marginBottom: '24px',
            padding: '8px 16px',
            background: 'var(--primary)',
            color: 'white',
            borderRadius: 'var(--radius-md)',
            textDecoration: 'none',
            transition: 'var(--transition)'
          }}
        >
          View on Platform
        </a>
      )}

      {slang_terms && slang_terms.length > 0 && (
        <div style={{ marginBottom: '24px' }}>
          <h3 style={{ color: 'var(--accent)', marginBottom: '16px', fontSize: '1.1rem' }}>
            Slang Terms Used ({slang_terms.length})
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {slang_terms.map((term) => (
              <div
                key={term.id}
                onClick={() => onSlangClick?.(term.word)}
                style={{
                  padding: '12px',
                  background: 'var(--background-tertiary)',
                  border: '1px solid var(--border)',
                  borderRadius: 'var(--radius-md)',
                  cursor: 'pointer',
                  transition: 'var(--transition)',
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
                <p style={{ color: 'var(--primary)', fontWeight: '600', marginBottom: '4px' }}>
                  {term.word}
                </p>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                  {term.definition}
                </p>
                {term.lyric_excerpt && (
                  <p style={{ 
                    color: 'var(--text-tertiary)', 
                    fontSize: '0.85rem',
                    fontStyle: 'italic',
                    marginTop: '8px',
                    borderLeft: '2px solid var(--accent)',
                    paddingLeft: '8px'
                  }}>
                    "{term.lyric_excerpt}"
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {lyrics && (
        <div>
          <h3 style={{ color: 'var(--accent)', marginBottom: '12px', fontSize: '1.1rem' }}>
            Lyrics Preview
          </h3>
          <div className="lyrics-container">
            {lyrics}
          </div>
        </div>
      )}
    </div>
  )
}
