'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'
import { useParams } from 'next/navigation'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface SlangTerm {
  id: number
  word: string
  definition: string
  example?: string
  category?: string
  songs_using?: any[]
}

export default function SlangPage() {
  const params = useParams()
  const word = params.word as string
  const [term, setTerm] = useState<SlangTerm | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (word) {
      loadSlangTerm(decodeURIComponent(word))
    }
  }, [word])

  const loadSlangTerm = async (termWord: string) => {
    setLoading(true)
    try {
      const response = await axios.get(`${API_URL}/api/slang/${encodeURIComponent(termWord)}`)
      const termData = response.data.term
      // Attach songs_using to term
      if (response.data.songs_using) {
        termData.songs_using = response.data.songs_using
      }
      setTerm(termData)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Slang term not found')
    } finally {
      setLoading(false)
    }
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

  if (error || !term) {
    return (
      <main>
        <div className="container">
          <div className="error">{error || 'Slang term not found'}</div>
        </div>
      </main>
    )
  }

  // Update document title when term loads
  useEffect(() => {
    if (term) {
      document.title = `${term.word} - Slang Master`
      const metaDescription = document.querySelector('meta[name="description"]')
      if (metaDescription) {
        metaDescription.setAttribute('content', `Learn what "${term.word}" means in hip-hop slang. ${term.definition.substring(0, 150)}...`)
      }
    }
  }, [term])

  return (
    <main>
        <div className="header">
        <div className="container">
          <h1>Slang Master</h1>
        </div>
      </div>

      <div className="container">
        <div className="result-card" style={{ maxWidth: '800px', margin: '0 auto' }}>
          <h1 style={{ fontSize: '2.5rem', marginBottom: '20px' }}>{term.word}</h1>
          
          {term.category && (
            <span className="category">{term.category}</span>
          )}

          <div style={{ marginTop: '30px' }}>
            <h2 style={{ color: '#667eea', marginBottom: '15px' }}>Definition</h2>
            <p style={{ fontSize: '1.1rem', lineHeight: '1.8', color: '#555' }}>
              {term.definition}
            </p>
          </div>

          {term.example && (
            <div style={{ marginTop: '30px' }}>
              <h2 style={{ color: '#667eea', marginBottom: '15px' }}>Example</h2>
              <div className="example" style={{ fontSize: '1.1rem', padding: '15px' }}>
                {term.example}
              </div>
            </div>
          )}

          {term.songs_using && term.songs_using.length > 0 && (
            <div style={{ marginTop: '30px' }}>
              <h2 style={{ color: '#667eea', marginBottom: '15px' }}>
                Songs Using "{term.word}"
              </h2>
              <div style={{ display: 'grid', gap: '15px' }}>
                {term.songs_using.map((song: any) => (
                  <div key={song.id} className="song-card">
                    <h3>{song.title}</h3>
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
                ))}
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
