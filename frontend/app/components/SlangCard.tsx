'use client'

import React from 'react'

interface SlangCardProps {
  word: string
  definition: string
  example?: string
  category?: string
  onSelect?: (word: string) => void
}

export default function SlangCard({
  word,
  definition,
  example,
  category,
  onSelect
}: SlangCardProps) {
  return (
    <div className="result-card">
      <h3 onClick={() => onSelect?.(word)}>
        {word}
      </h3>
      {category && <span className="category">{category}</span>}
      <p className="definition">{definition}</p>
      {example && (
        <p className="example">
          <strong>Example:</strong> {example}
        </p>
      )}
    </div>
  )
}
