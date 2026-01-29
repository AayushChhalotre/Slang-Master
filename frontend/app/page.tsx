'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'
import Header from './components/Header'
import SearchBar from './components/SearchBar'
import SlangCard from './components/SlangCard'
import SongCard from './components/SongCard'
import Modal from './components/Modal'
import SlangDetails from './components/SlangDetails'
import SongDetails from './components/SongDetails'
import LoadingSpinner from './components/LoadingSpinner'
import ErrorAlert from './components/ErrorAlert'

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
  genre?: string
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
  const [showSlangModal, setShowSlangModal] = useState(false)
  const [showSongModal, setShowSongModal] = useState(false)

  // Load trending songs on mount
  useEffect(() => {
    loadTrendingSongs()
  }, [])

  const loadTrendingSongs = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/songs/trending?limit=10`)
      setTrendingSongs(response.data.songs || [])
    } catch (err) {
      console.error('[v0] Error loading trending songs:', err)
      setError('Failed to load trending songs')
    }
  }

  const handleSearch = async (query: string) => {
    if (!query.trim()) return

    setSearchQuery(query)
    setLoading(true)
    setError(null)

    try {
      const response = await axios.get(`${API_URL}/api/slang/search`, {
        params: { q: query, limit: 20 }
      })
      setResults(response.data.results || [])
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || 'Error searching slang terms'
      setError(errorMsg)
      setResults([])
      console.error('[v0] Search error:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleSlangClick = async (word: string) => {
    try {
      const response = await axios.get(`${API_URL}/api/slang/${encodeURIComponent(word)}`)
      const termData = response.data.term
      if (response.data.songs_using) {
        termData.songs_using = response.data.songs_using
      }
      setSelectedSlang(termData)
      setShowSlangModal(true)
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || 'Error loading slang details'
      setError(errorMsg)
      console.error('[v0] Slang click error:', err)
    }
  }

  const handleSongClick = async (songId: number) => {
    try {
      const response = await axios.get(`${API_URL}/api/songs/${songId}`)
      const songData = response.data.song
      if (response.data.slang_terms) {
        songData.slang_terms = response.data.slang_terms
      }
      setSelectedSong(songData)
      setShowSongModal(true)
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || 'Error loading song details'
      setError(errorMsg)
      console.error('[v0] Song click error:', err)
    }
  }

  const handleCloseSlangModal = () => {
    setShowSlangModal(false)
    setSelectedSlang(null)
  }

  const handleCloseSongModal = () => {
    setShowSongModal(false)
    setSelectedSong(null)
  }

  const handleDismissError = () => {
    setError(null)
  }

  return (
    <main>
      <Header 
        title="Slang Master" 
        subtitle="Understand hip-hop slang through trending songs"
      />

      <div className="container">
        {/* Search Section */}
        <SearchBar 
          onSearch={handleSearch} 
          isLoading={loading}
          placeholder="Search slang terms (e.g., 'cap', 'drip', 'fire')..."
        />

        {/* Error Alert */}
        {error && (
          <ErrorAlert 
            message={error} 
            onDismiss={handleDismissError}
          />
        )}

        {/* Search Results */}
        {loading && <LoadingSpinner message="Searching slang terms..." />}

        {results.length > 0 && !loading && (
          <section>
            <h2 style={{ 
              color: 'var(--text-primary)', 
              marginBottom: '24px',
              fontSize: '1.5rem',
              fontWeight: '600'
            }}>
              Search Results ({results.length})
            </h2>
            <div className="results-grid">
              {results.map((term) => (
                <SlangCard
                  key={term.id}
                  word={term.word}
                  definition={term.definition}
                  example={term.example}
                  category={term.category}
                  onSelect={() => handleSlangClick(term.word)}
                />
              ))}
            </div>
          </section>
        )}

        {/* No Results Message */}
        {!loading && results.length === 0 && searchQuery && (
          <div style={{
            textAlign: 'center',
            padding: '60px 40px',
            color: 'var(--text-secondary)'
          }}>
            <p style={{ fontSize: '1.1rem' }}>
              No slang terms found for "{searchQuery}". Try searching for other terms!
            </p>
          </div>
        )}

        {/* Trending Songs Section */}
        {!searchQuery && trendingSongs.length > 0 && (
          <section style={{ marginTop: '60px' }}>
            <h2 style={{ 
              color: 'var(--text-primary)', 
              marginBottom: '24px',
              fontSize: '1.5rem',
              fontWeight: '600'
            }}>
              Trending Songs
            </h2>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              {trendingSongs.map((song) => (
                <SongCard
                  key={song.id}
                  id={song.id}
                  title={song.title}
                  artist={song.artist}
                  genre={song.genre}
                  onSelect={() => handleSongClick(song.id)}
                />
              ))}
            </div>
          </section>
        )}
      </div>

      {/* Slang Details Modal */}
      {selectedSlang && (
        <Modal
          isOpen={showSlangModal}
          onClose={handleCloseSlangModal}
          title={selectedSlang.word}
        >
          <SlangDetails
            word={selectedSlang.word}
            definition={selectedSlang.definition}
            example={selectedSlang.example}
            category={selectedSlang.category}
            songs_using={selectedSlang.songs_using}
            onSongClick={(songId) => {
              const song = selectedSlang.songs_using?.find(s => s.id === songId)
              if (song) {
                handleSongClick(songId)
              }
            }}
          />
        </Modal>
      )}

      {/* Song Details Modal */}
      {selectedSong && (
        <Modal
          isOpen={showSongModal}
          onClose={handleCloseSongModal}
          title={selectedSong.title}
        >
          <SongDetails
            title={selectedSong.title}
            artist={selectedSong.artist}
            genre={selectedSong.genre}
            lyrics={selectedSong.lyrics}
            url={selectedSong.url}
            slang_terms={selectedSong.slang_terms}
            onSlangClick={(word) => {
              handleCloseSlangModal()
              handleSlangClick(word)
            }}
          />
        </Modal>
      )}
    </main>
  )
}
