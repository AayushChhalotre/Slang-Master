'use client'

import React from 'react'

interface Song {
  id: number
  title: string
  artist: string
  url?: string
}

interface SlangDetailsProps {
  word: string
  definition: string
  example?: string
  category?: string
  songs_using?: Song[]
  onSongClick?: (songId: number) => void
}

export default function SlangDetails({
  word,
  definition,
  example,
  category,
  songs_using = [],
  onSongClick
}: SlangDetailsProps) {
  return (
    <div>
      <div style={{ marginBottom: '24px' }}>
        <h2 style={{ color: 'var(--primary)', marginBottom: '8px' }}>{word}</h2>
        {category && <span className="category">{category}</span>}
      </div>

      <div style={{ marginBottom: '24px' }}>
        <h3 style={{ color: 'var(--accent)', marginBottom: '8px', fontSize: '1.1rem' }}>
          Definition
        </h3>
        <p style={{ color: 'var(--text-secondary)', lineHeight: '1.6' }}>
          {definition}
        </p>
      </div>

      {example && (
        <div style={{ marginBottom: '24px' }}>
          <h3 style={{ color: 'var(--accent)', marginBottom: '8px', fontSize: '1.1rem' }}>
            Example
          </h3>
          <p style={{ 
            color: 'var(--text-secondary)', 
            fontStyle: 'italic',
            borderLeft: '3px solid var(--primary)',
            paddingLeft: '12px'
          }}>
            {example}
          </p>
        </div>
      )}

      {songs_using && songs_using.length > 0 && (
        <div>
          <h3 style={{ color: 'var(--accent)', marginBottom: '16px', fontSize: '1.1rem' }}>
            Used in Songs ({songs_using.length})
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {songs_using.map((song) => (
              <div
                key={song.id}
                onClick={() => onSongClick?.(song.id)}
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
                  {song.title}
                </p>
                <p style={{ color: 'var(--text-tertiary)', fontSize: '0.9rem' }}>
                  {song.artist}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
