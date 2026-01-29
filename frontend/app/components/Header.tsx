import React from 'react'

interface HeaderProps {
  title?: string
  subtitle?: string
}

export default function Header({ 
  title = 'Slang Master',
  subtitle = 'Understand hip-hop slang through trending songs'
}: HeaderProps) {
  return (
    <header className="header">
      <div className="container">
        <h1>{title}</h1>
        {subtitle && <p>{subtitle}</p>}
      </div>
    </header>
  )
}
