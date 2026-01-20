/**
 * Analytics component for tracking user behavior
 * Ready for Google Analytics integration
 */

'use client'

import { useEffect } from 'react'

declare global {
  interface Window {
    gtag?: (...args: any[]) => void
  }
}

export function trackEvent(action: string, category: string, label?: string, value?: number) {
  // Google Analytics 4 event tracking
  if (typeof window !== 'undefined' && window.gtag) {
    window.gtag('event', action, {
      event_category: category,
      event_label: label,
      value: value
    })
  }
  
  // Custom analytics endpoint (optional)
  if (process.env.NEXT_PUBLIC_ANALYTICS_ENDPOINT) {
    fetch(process.env.NEXT_PUBLIC_ANALYTICS_ENDPOINT, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        action,
        category,
        label,
        value,
        timestamp: Date.now(),
        url: window.location.href
      })
    }).catch(err => console.error('Analytics error:', err))
  }
  
  console.log('Event tracked:', { action, category, label, value })
}

export function Analytics() {
  useEffect(() => {
    // Initialize Google Analytics if available
    const gaId = process.env.NEXT_PUBLIC_GA_ID
    
    if (gaId && typeof window !== 'undefined') {
      // Load Google Analytics script
      const script1 = document.createElement('script')
      script1.async = true
      script1.src = `https://www.googletagmanager.com/gtag/js?id=${gaId}`
      document.head.appendChild(script1)
      
      const script2 = document.createElement('script')
      script2.innerHTML = `
        window.dataLayer = window.dataLayer || [];
        function gtag(){dataLayer.push(arguments);}
        gtag('js', new Date());
        gtag('config', '${gaId}');
      `
      document.head.appendChild(script2)
    }
  }, [])

  return null
}
