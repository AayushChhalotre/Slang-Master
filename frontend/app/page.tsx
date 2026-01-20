'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface SlangTerm {
  id: number
  word: string
  definition: string
  example?: string
  category?: string
  songs_using?: any[]
}

interface Song {
  id: number
  title: string
  artist: string
  lyrics?: string
  url?: string
  slang_terms?: SlangTerm[]
}

export default function Home() {
  const [searchQuery, setSearchQuery] = useState('')
  const [results, setResults] = useState<SlangTerm[]>([])
  const [trendingSongs, setTrendingSongs] = useState<Song[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [selectedSlang, setSelectedSlang] = useState<SlangTerm | null>(null)
  const [selectedSong, setSelectedSong] = useState<Song | null>(null)

  useEffect(() => {
    loadTrendingSongs()
  }, [])

  const loadTrendingSongs = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/songs/trending?limit=10`)
      setTrendingSongs(response.data.songs || [])
    } catch (err) {
      console.error('Error loading trending songs:', err)
    }
  }

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!searchQuery.trim()) return

    setLoading(true)
    setError(null)

    try {
      const response = await axios.get(`${API_URL}/api/slang/search`, {
        params: { q: searchQuery, limit: 20 }
      })
      setResults(response.data.results || [])
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error searching slang terms')
      setResults([])
    } finally {
      setLoading(false)
    }
  }

  const handleSlangClick = async (word: string) => {
    try {
      const response = await axios.get(`${API_URL}/api/slang/${encodeURIComponent(word)}`)
      const termData = response.data.term
      // Attach songs_using to term
      if (response.data.songs_using) {
        termData.songs_using = response.data.songs_using
      }
      setSelectedSlang(termData)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error loading slang details')
    }
  }

  const handleSongClick = async (songId: number) => {
    try {
      const response = await axios.get(`${API_URL}/api/songs/${songId}`)
      const songData = response.data.song
      // Attach slang terms to song
      if (response.data.slang_terms) {
        songData.slang_terms = response.data.slang_terms
      }
      setSelectedSong(songData)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error loading song details')
    }
  }

  const highlightSlangInLyrics = (lyrics: string, slangTerms: SlangTerm[]) => {
    if (!slangTerms || slangTerms.length === 0) return lyrics

    let highlighted = lyrics
    slangTerms.forEach(term => {
      const regex = new RegExp(`\\b${term.word}\\b`, 'gi')
      highlighted = highlighted.replace(
        regex,
        `<span class="slang-highlight" onclick="handleSlangClick('${term.word}')">${term.word}</span>`
      )
    })
    return highlighted
  }

  return (
    <main>
      <div className="header">
        <div className="container">
          <h1>🎵 Slang Master</h1>
          <p style={{ textAlign: 'center', color: '#666', marginTop: '10px' }}>
            Understand hip-hop slang through trending songs
          </p>
        </div>
      </div>

      <div className="container">
        <div className="search-container">
          <form onSubmit={handleSearch}>
            <input
              type="text"
              className="search-input"
              placeholder="Search slang terms (e.g., 'cap', 'drip', 'fire')..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </form>
        </div>

        {error && <div className="error">{error}</div>}

        {loading && <div className="loading">Searching...</div>}

        {results.length > 0 && (
          <div>
            <h2 style={{ color: 'white', marginBottom: '20px' }}>
              Search Results ({results.length})
            </h2>
            <div className="results-grid">
              {results.map((term) => (
                <div key={term.id} className="result-card">
                  <h3 onClick={() => handleSlangClick(term.word)} style={{ cursor: 'pointer' }}>
                    {term.word}
                  </h3>
                  {term.category && (
                    <span className="category">{term.category}</span>
                  )}
                  <div className="definition">{term.definition}</div>
                  {term.example && (
                    <div className="example">Example: {term.example}</div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        <div style={{ marginTop: '40px' }}>
          <h2 style={{ color: 'white', marginBottom: '20px' }}>🔥 Trending Hip-Hop Songs</h2>
          {trendingSongs.length > 0 ? (
            trendingSongs.map((song) => (
              <div key={song.id} className="song-card">
                <h3 onClick={() => handleSongClick(song.id)} style={{ cursor: 'pointer' }}>
                  {song.title}
                </h3>
                <div className="artist">by {song.artist}</div>
                {song.url && (
                  <a
                    href={song.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    style={{ color: '#667eea', textDecoration: 'underline' }}
                  >
                    View on Genius →
                  </a>
                )}
              </div>
            ))
          ) : (
            <div className="loading">Loading trending songs...</div>
          )}
        </div>

        {selectedSlang && (
          <div className="modal" onClick={() => setSelectedSlang(null)}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
              <span className="modal-close" onClick={() => setSelectedSlang(null)}>&times;</span>
              <h2>{selectedSlang.word}</h2>
              {selectedSlang.category && (
                <span className="category">{selectedSlang.category}</span>
              )}
              <p style={{ marginTop: '15px', lineHeight: '1.8' }}>
                <strong>Definition:</strong> {selectedSlang.definition}
              </p>
              {selectedSlang.example && (
                <p style={{ marginTop: '15px', fontStyle: 'italic', color: '#666' }}>
                  <strong>Example:</strong> {selectedSlang.example}
                </p>
              )}
              {selectedSlang.songs_using && selectedSlang.songs_using.length > 0 && (
                <div style={{ marginTop: '20px' }}>
                  <h3>Used in songs:</h3>
                  <ul>
                    {selectedSlang.songs_using.map((song: any) => (
                      <li key={song.id} style={{ marginTop: '10px' }}>
                        <strong>{song.title}</strong> by {song.artist}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        )}

        {selectedSong && (
          <div className="modal" onClick={() => setSelectedSong(null)}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
              <span className="modal-close" onClick={() => setSelectedSong(null)}>&times;</span>
              <h2>{selectedSong.title}</h2>
              <p className="artist">by {selectedSong.artist}</p>
              {selectedSong.slang_terms && selectedSong.slang_terms.length > 0 && (
                <div style={{ marginTop: '15px' }}>
                  <h3>Slang terms in this song:</h3>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px', marginTop: '10px' }}>
                    {selectedSong.slang_terms.map((term) => (
                      <span
                        key={term.id}
                        className="slang-highlight"
                        onClick={() => handleSlangClick(term.word)}
                        style={{ cursor: 'pointer' }}
                      >
                        {term.word}
                      </span>
                    ))}
                  </div>
                </div>
              )}
              {selectedSong.lyrics && (
                <div className="lyrics-container" style={{ marginTop: '20px' }}>
                  {selectedSong.lyrics.split('\n').map((line, idx) => (
                    <div key={idx}>{line}</div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </main>
  )
}
