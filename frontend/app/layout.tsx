import './globals.css'
import type { Metadata } from 'next'
import { Analytics } from './components/Analytics'
import { AuthProvider } from './context/AuthContext'
import Navigation from './components/Navigation'

export const metadata: Metadata = {
  title: 'Slang Master - Understand Hip-Hop Slang',
  description: 'Learn hip-hop slang through trending songs and lyrics. PG-13 educational platform.',
  keywords: 'hip-hop slang, rap slang, urban dictionary, slang terms, rap lyrics',
  openGraph: {
    title: 'Slang Master - Understand Hip-Hop Slang',
    description: 'Learn hip-hop slang through trending songs and lyrics. PG-13 educational platform.',
    type: 'website',
  },
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>
        <AuthProvider>
          <Navigation />
          <Analytics />
          {children}
        </AuthProvider>
      </body>
    </html>
  )
}
