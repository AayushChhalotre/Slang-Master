'use client'

import { useState, useEffect } from 'react'

interface AdvancedSearchProps {
  onSearch: (filters: SearchFilters) => void
  isLoading?: boolean
}

export interface SearchFilters {
  query: string
  category?: string
  sortBy: 'relevance' | 'alphabetical' | 'trending'
}

export default function AdvancedSearch({ onSearch, isLoading = false }: AdvancedSearchProps) {
  const [query, setQuery] = useState('')
  const [category, setCategory] = useState('')
  const [sortBy, setSortBy] = useState<'relevance' | 'alphabetical' | 'trending'>('relevance')
  const [categories, setCategories] = useState<string[]>([])

  useEffect(() => {
    fetchCategories()
  }, [])

  const fetchCategories = async () => {
    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/slang/categories`
      )
      const data = await response.json()
      setCategories(data.categories || [])
    } catch (err) {
      console.error('[v0] Error fetching categories:', err)
    }
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (query.trim()) {
      onSearch({
        query,
        category: category || undefined,
        sortBy
      })
    }
  }

  return (
    <form onSubmit={handleSubmit} style={{
      background: 'linear-gradient(135deg, var(--background-secondary) 0%, var(--background-tertiary) 100%)',
      border: '1px solid var(--border)',
      padding: '24px',
      borderRadius: 'var(--radius-lg)',
      display: 'flex',
      flexDirection: 'column',
      gap: '16px',
      marginBottom: '32px'
    }}>
      <div>
        <label style={{
          display: 'block',
          marginBottom: '8px',
          color: 'var(--text-primary)',
          fontWeight: '500'
        }}>
          Search Query
        </label>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search slang terms..."
          disabled={isLoading}
          style={{
            width: '100%',
            padding: '12px',
            background: 'var(--background-tertiary)',
            border: '1px solid var(--border)',
            borderRadius: 'var(--radius-md)',
            color: 'var(--text-primary)',
            fontSize: '1rem'
          }}
        />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px' }}>
        <div>
          <label style={{
            display: 'block',
            marginBottom: '8px',
            color: 'var(--text-primary)',
            fontWeight: '500'
          }}>
            Category
          </label>
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            disabled={isLoading}
            style={{
              width: '100%',
              padding: '12px',
              background: 'var(--background-tertiary)',
              border: '1px solid var(--border)',
              borderRadius: 'var(--radius-md)',
              color: 'var(--text-primary)',
              fontSize: '1rem'
            }}
          >
            <option value="">All Categories</option>
            {categories.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label style={{
            display: 'block',
            marginBottom: '8px',
            color: 'var(--text-primary)',
            fontWeight: '500'
          }}>
            Sort By
          </label>
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value as any)}
            disabled={isLoading}
            style={{
              width: '100%',
              padding: '12px',
              background: 'var(--background-tertiary)',
              border: '1px solid var(--border)',
              borderRadius: 'var(--radius-md)',
              color: 'var(--text-primary)',
              fontSize: '1rem'
            }}
          >
            <option value="relevance">Relevance</option>
            <option value="alphabetical">Alphabetical</option>
            <option value="trending">Trending</option>
          </select>
        </div>
      </div>

      <button
        type="submit"
        disabled={isLoading}
        style={{
          padding: '12px 24px',
          background: isLoading ? 'var(--primary-dark)' : 'var(--primary)',
          color: 'white',
          border: 'none',
          borderRadius: 'var(--radius-md)',
          fontSize: '1rem',
          fontWeight: '600',
          cursor: isLoading ? 'not-allowed' : 'pointer',
          transition: 'var(--transition)',
          opacity: isLoading ? 0.7 : 1
        }}
      >
        {isLoading ? 'Searching...' : 'Search'}
      </button>
    </form>
  )
}
