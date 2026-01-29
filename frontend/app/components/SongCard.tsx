'use client'

import React from 'react'

interface SongCardProps {
  title: string
  artist: string
  genre?: string
  onSelect?: (songId: number) => void
  id?: number
}

export default function SongCard({
  title,
  artist,
  genre,
  onSelect,
  id = 0
}: SongCardProps) {
  return (
    <div className="song-card" onClick={() => onSelect?.(id)}>
      <h3>{title}</h3>
      <p className="artist">by {artist}</p>
      {genre && (
        <p style={{ fontSize: '0.9rem', color: 'var(--text-tertiary)' }}>
          Genre: {genre}
        </p>
      )}
    </div>
  )
}
