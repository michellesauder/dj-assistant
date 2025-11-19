import { useState } from 'react'
import { AnalysisResult } from '@/types'
import styles from './ExportButton.module.css'

interface ExportButtonProps {
  result: AnalysisResult
  apiUrl: string
}

const ExportButton = ({ result, apiUrl }: ExportButtonProps) => {
  const [loading, setLoading] = useState(false)
  const [exportFormat, setExportFormat] = useState<'cue' | 'serato' | 'rekordbox'>('cue')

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

  return (
    <div className={styles.exportContainer}>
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
      </div>
    </div>
  )
}

export default ExportButton

