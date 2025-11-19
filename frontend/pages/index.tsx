import { useState } from 'react'
import Head from 'next/head'
import FileUpload from '@/components/FileUpload'
import ResultsDisplay from '@/components/ResultsDisplay'
import { AnalysisResult } from '@/types'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5001'

export default function Home() {
  const [results, setResults] = useState<AnalysisResult[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleAnalyzeSingle = async (file: File) => {
    setLoading(true)
    setError(null)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch(`${API_URL}/api/analyze`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || 'Analysis failed')
      }

      const data = await response.json()
      setResults([data])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  const handleAnalyzeBatch = async (files: File[]) => {
    setLoading(true)
    setError(null)

    try {
      const formData = new FormData()
      files.forEach(file => {
        formData.append('files', file)
      })

      const response = await fetch(`${API_URL}/api/analyze/batch`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || 'Batch analysis failed')
      }

      const data = await response.json()
      setResults(data.results || [])
      
      if (data.errors && data.errors.length > 0) {
        console.warn('Some files had errors:', data.errors)
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <Head>
        <title>DJ Assistant - AI Cue Point Generator</title>
        <meta name="description" content="AI-Powered DJ Cue Point Generator" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      <div className="app">
        <div className="container">
          <header className="header">
            <h1>🎧 DJ Assistant</h1>
            <p>AI-Powered Cue Point Generator</p>
          </header>

          <FileUpload
            onAnalyzeSingle={handleAnalyzeSingle}
            onAnalyzeBatch={handleAnalyzeBatch}
            loading={loading}
          />

          {error && (
            <div className="error-message">
              ⚠️ {error}
            </div>
          )}

          {results.length > 0 && (
            <ResultsDisplay results={results} apiUrl={API_URL} />
          )}
        </div>
      </div>
    </>
  )
}

