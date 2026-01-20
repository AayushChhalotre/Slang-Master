'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'
import { useParams } from 'next/navigation'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface Song {
  id: number
  title: string
  artist: string
  lyrics?: string
  url?: string
  slang_terms?: any[]
}

export default function SongPage() {
  const params = useParams()
  const songId = params.id as string
  const [song, setSong] = useState<Song | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (songId) {
      loadSong(parseInt(songId))
    }
  }, [songId])

  const loadSong = async (id: number) => {
    setLoading(true)
    try {
      const response = await axios.get(`${API_URL}/api/songs/${id}`)
      const songData = response.data.song
      // Attach slang terms to song
      if (response.data.slang_terms) {
        songData.slang_terms = response.data.slang_terms
      }
      setSong(songData)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Song not found')
    } finally {
      setLoading(false)
    }
  }

  const handleSlangClick = (word: string) => {
    window.location.href = `/slang/${encodeURIComponent(word)}`
  }

  if (loading) {
    return (
      <main>
        <div className="container">
          <div className="loading">Loading...</div>
        </div>
      </main>
    )
  }

  if (error || !song) {
    return (
      <main>
        <div className="container">
          <div className="error">{error || 'Song not found'}</div>
        </div>
      </main>
    )
  }

  return (
    <main>
      <div className="header">
        <div className="container">
          <h1>Slang Master</h1>
        </div>
      </div>

      <div className="container">
        <div className="song-card" style={{ maxWidth: '900px', margin: '0 auto' }}>
          <h1 style={{ fontSize: '2.5rem', marginBottom: '10px' }}>{song.title}</h1>
          <div className="artist" style={{ fontSize: '1.3rem', marginBottom: '20px' }}>
            by {song.artist}
          </div>

          {song.url && (
            <a
              href={song.url}
              target="_blank"
              rel="noopener noreferrer"
              style={{
                color: '#667eea',
                textDecoration: 'underline',
                fontSize: '1.1rem',
                display: 'inline-block',
                marginBottom: '30px'
              }}
            >
              View on Genius →
            </a>
          )}

          {song.slang_terms && song.slang_terms.length > 0 && (
            <div style={{ marginTop: '30px', marginBottom: '30px' }}>
              <h2 style={{ color: '#667eea', marginBottom: '15px' }}>
                Slang Terms in This Song ({song.slang_terms.length})
              </h2>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px' }}>
                {song.slang_terms.map((term: any) => (
                  <span
                    key={term.id}
                    className="slang-highlight"
                    onClick={() => handleSlangClick(term.word)}
                    style={{ cursor: 'pointer', fontSize: '1.1rem', padding: '8px 15px' }}
                  >
                    {term.word}
                  </span>
                ))}
              </div>
            </div>
          )}

          {song.lyrics && (
            <div style={{ marginTop: '30px' }}>
              <h2 style={{ color: '#667eea', marginBottom: '15px' }}>Lyrics</h2>
              <div className="lyrics-container">
                {song.lyrics.split('\n').map((line, idx) => {
                  // Highlight slang terms in lyrics
                  let highlightedLine = line
                  if (song.slang_terms) {
                    song.slang_terms.forEach((term: any) => {
                      const regex = new RegExp(`\\b${term.word}\\b`, 'gi')
                      highlightedLine = highlightedLine.replace(
                        regex,
                        (match) => `<span class="slang-highlight" onclick="window.location.href='/slang/${encodeURIComponent(term.word)}'">${match}</span>`
                      )
                    })
                  }
                  return (
                    <div
                      key={idx}
                      dangerouslySetInnerHTML={{ __html: highlightedLine }}
                      style={{ marginBottom: '5px' }}
                    />
                  )
                })}
              </div>
            </div>
          )}

          <div style={{ marginTop: '40px', textAlign: 'center' }}>
            <a
              href="/"
              style={{
                color: '#667eea',
                textDecoration: 'underline',
                fontSize: '1.1rem'
              }}
            >
              ← Back to Search
            </a>
          </div>
        </div>
      </div>
    </main>
  )
}
