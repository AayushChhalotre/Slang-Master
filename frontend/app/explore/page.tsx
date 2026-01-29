'use client'

import { useState } from 'react'
import axios from 'axios'
import Header from '../components/Header'
import AdvancedSearch, { SearchFilters } from '../components/AdvancedSearch'
import TrendingAnalytics from '../components/TrendingAnalytics'
import SlangCard from '../components/SlangCard'
import Modal from '../components/Modal'
import SlangDetails from '../components/SlangDetails'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorAlert from '../components/ErrorAlert'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface SlangTerm {
  id: number
  word: string
  definition: string
  example?: string
  category?: string
  songs_using?: any[]
}

export default function ExplorePage() {
  const [results, setResults] = useState<SlangTerm[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [selectedSlang, setSelectedSlang] = useState<SlangTerm | null>(null)
  const [showModal, setShowModal] = useState(false)
  const [hasSearched, setHasSearched] = useState(false)
  const [activeTab, setActiveTab] = useState<'trending' | 'search'>('trending')

  const handleAdvancedSearch = async (filters: SearchFilters) => {
    setLoading(true)
    setError(null)
    setHasSearched(true)
    setActiveTab('search')

    try {
      const response = await axios.get(`${API_URL}/api/slang/advanced-search`, {
        params: {
          q: filters.query,
          category: filters.category,
          sort_by: filters.sortBy,
          limit: 50
        }
      })
      setResults(response.data.results || [])
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || 'Error searching slang terms'
      setError(errorMsg)
      setResults([])
      console.error('[v0] Advanced search error:', err)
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
      setShowModal(true)
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || 'Error loading slang details'
      setError(errorMsg)
      console.error('[v0] Slang click error:', err)
    }
  }

  const handleCloseModal = () => {
    setShowModal(false)
    setSelectedSlang(null)
  }

  const handleDismissError = () => {
    setError(null)
  }

  return (
    <main>
      <Header 
        title="Explore Slang" 
        subtitle="Discover slang terms with advanced filtering and analytics"
      />

      <div className="container">
        {/* Tabs */}
        <div style={{
          display: 'flex',
          gap: '16px',
          marginBottom: '32px',
          borderBottom: '1px solid var(--border)',
          paddingBottom: '16px'
        }}>
          <button
            onClick={() => setActiveTab('trending')}
            style={{
              padding: '8px 16px',
              background: activeTab === 'trending' ? 'var(--primary)' : 'transparent',
              color: activeTab === 'trending' ? 'white' : 'var(--text-secondary)',
              border: 'none',
              borderRadius: 'var(--radius-md)',
              cursor: 'pointer',
              fontWeight: '600',
              transition: 'var(--transition)'
            }}
          >
            Trending
          </button>
          <button
            onClick={() => setActiveTab('search')}
            style={{
              padding: '8px 16px',
              background: activeTab === 'search' ? 'var(--primary)' : 'transparent',
              color: activeTab === 'search' ? 'white' : 'var(--text-secondary)',
              border: 'none',
              borderRadius: 'var(--radius-md)',
              cursor: 'pointer',
              fontWeight: '600',
              transition: 'var(--transition)'
            }}
          >
            Advanced Search
          </button>
        </div>

        {/* Error Alert */}
        {error && (
          <ErrorAlert 
            message={error} 
            onDismiss={handleDismissError}
          />
        )}

        {/* Trending Tab */}
        {activeTab === 'trending' && (
          <TrendingAnalytics 
            onTermClick={(word) => handleSlangClick(word)}
          />
        )}

        {/* Search Tab */}
        {activeTab === 'search' && (
          <>
            <AdvancedSearch 
              onSearch={handleAdvancedSearch}
              isLoading={loading}
            />

            {loading && <LoadingSpinner message="Searching slang terms..." />}

            {results.length > 0 && !loading && (
              <section>
                <h2 style={{
                  color: 'var(--text-primary)',
                  marginBottom: '24px',
                  fontSize: '1.5rem',
                  fontWeight: '600'
                }}>
                  Results ({results.length})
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

            {!loading && hasSearched && results.length === 0 && (
              <div style={{
                textAlign: 'center',
                padding: '60px 40px',
                color: 'var(--text-secondary)'
              }}>
                <p style={{ fontSize: '1.1rem' }}>
                  No slang terms found. Try different search criteria!
                </p>
              </div>
            )}

            {!hasSearched && (
              <div style={{
                textAlign: 'center',
                padding: '60px 40px',
                background: 'var(--background-secondary)',
                border: '1px dashed var(--border)',
                borderRadius: 'var(--radius-lg)',
                color: 'var(--text-secondary)'
              }}>
                <p style={{ fontSize: '1.1rem' }}>
                  Use the advanced search form above to discover slang terms
                </p>
              </div>
            )}
          </>
        )}
      </div>

      {/* Slang Details Modal */}
      {selectedSlang && (
        <Modal
          isOpen={showModal}
          onClose={handleCloseModal}
          title={selectedSlang.word}
        >
          <SlangDetails
            word={selectedSlang.word}
            definition={selectedSlang.definition}
            example={selectedSlang.example}
            category={selectedSlang.category}
            songs_using={selectedSlang.songs_using}
            onSongClick={() => {
              // Could navigate to song details if needed
              console.log('[v0] Song click from explore')
            }}
          />
        </Modal>
      )}
    </main>
  )
}
