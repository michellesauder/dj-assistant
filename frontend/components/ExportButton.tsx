import { useState, useRef } from 'react'
import { AnalysisResult } from '@/types'
import styles from './ExportButton.module.css'

interface ExportButtonProps {
  result: AnalysisResult
  apiUrl: string
}

const ExportButton = ({ result, apiUrl }: ExportButtonProps) => {
  const [loading, setLoading] = useState(false)
  const [exportFormat, setExportFormat] = useState<'cue' | 'serato' | 'rekordbox' | 'mp3'>('cue')
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleExport = async (format: 'cue' | 'serato' | 'rekordbox') => {
    setLoading(true)
    setExportFormat(format)

    try {
      const response = await fetch(`${apiUrl}/api/export`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          filename: result.filename,
          cue_points: result.cue_points,
          format: format,
        }),
      })

      if (!response.ok) {
        throw new Error('Export failed')
      }

      // Get the file blob
      const blob = await response.blob()
      
      // Determine file extension
      const extensions: { [key: string]: string } = {
        cue: 'cue',
        serato: 'csv',
        rekordbox: 'xml',
      }
      const extension = extensions[format] || 'txt'
      const baseFilename = result.filename.replace(/\.[^/.]+$/, '')
      const filename = `${baseFilename}_cues.${extension}`

      // Download the file
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = filename
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    } catch (error) {
      alert('Failed to export cue points. Please try again.')
      console.error('Export error:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleEmbedMP3 = () => {
    // Trigger file input to get the original MP3 file
    fileInputRef.current?.click()
  }

  const handleFileSelected = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    // Check if it's an MP3 file
    if (!file.name.toLowerCase().endsWith('.mp3')) {
      alert('Please select an MP3 file to embed cue points.')
      return
    }

    setLoading(true)
    setExportFormat('mp3')

    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('cue_points', JSON.stringify(result.cue_points))

      const response = await fetch(`${apiUrl}/api/embed`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: 'Embedding failed' }))
        throw new Error(errorData.error || 'Failed to embed cue points')
      }

      // Get the file blob
      const blob = await response.blob()
      const baseFilename = file.name.replace(/\.[^/.]+$/, '')
      const filename = `${baseFilename}_with_cues.mp3`

      // Download the file
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = filename
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    } catch (error) {
      alert(error instanceof Error ? error.message : 'Failed to embed cue points. Please try again.')
      console.error('Embed error:', error)
    } finally {
      setLoading(false)
      // Reset file input
      if (fileInputRef.current) {
        fileInputRef.current.value = ''
      }
    }
  }

  return (
    <div className={styles.exportContainer}>
      <input
        ref={fileInputRef}
        type="file"
        accept="audio/mpeg,.mp3"
        onChange={handleFileSelected}
        style={{ display: 'none' }}
      />
      <div className={styles.exportButtons}>
        <button
          onClick={() => handleExport('cue')}
          disabled={loading}
          className={`${styles.exportBtn} ${styles.cueBtn}`}
          title="Export to standard CUE file format"
        >
          {loading && exportFormat === 'cue' ? '...' : '📄 CUE'}
        </button>
        <button
          onClick={() => handleExport('serato')}
          disabled={loading}
          className={`${styles.exportBtn} ${styles.seratoBtn}`}
          title="Export for Serato DJ"
        >
          {loading && exportFormat === 'serato' ? '...' : '🎛️ Serato'}
        </button>
        <button
          onClick={() => handleExport('rekordbox')}
          disabled={loading}
          className={`${styles.exportBtn} ${styles.rekordboxBtn}`}
          title="Export for Rekordbox"
        >
          {loading && exportFormat === 'rekordbox' ? '...' : '🎚️ Rekordbox'}
        </button>
        <button
          onClick={handleEmbedMP3}
          disabled={loading}
          className={`${styles.exportBtn} ${styles.mp3Btn}`}
          title="Download MP3 with embedded cue points (select original file)"
        >
          {loading && exportFormat === 'mp3' ? '...' : '🎵 MP3 with Cues'}
        </button>
      </div>
    </div>
  )
}

export default ExportButton

