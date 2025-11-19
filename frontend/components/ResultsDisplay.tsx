import { AnalysisResult } from '@/types'
import CuePointList from './CuePointList'
import ExportButton from './ExportButton'
import styles from './ResultsDisplay.module.css'

interface ResultsDisplayProps {
  results: AnalysisResult[]
  apiUrl: string
}

const ResultsDisplay = ({ results, apiUrl }: ResultsDisplayProps) => {
  const formatTime = (seconds: number): string => {
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  return (
    <div className={styles.resultsContainer}>
      <h2 className={styles.resultsTitle}>Analysis Results</h2>
      
      {results.map((result, index) => (
        <div key={index} className={styles.resultCard}>
          <div className={styles.resultHeader}>
            <div className={styles.resultInfo}>
              <h3>{result.filename}</h3>
              <div className={styles.resultMetadata}>
                <span className={styles.metadataItem}>
                  <span className={styles.label}>Duration:</span> {formatTime(result.duration)}
                </span>
                {result.bpm && (
                  <span className={styles.metadataItem}>
                    <span className={styles.label}>BPM:</span> {Math.round(result.bpm)}
                  </span>
                )}
                <span className={styles.metadataItem}>
                  <span className={styles.label}>Cue Points:</span> {result.cue_points.length}
                </span>
              </div>
            </div>
            
            <ExportButton
              result={result}
              apiUrl={apiUrl}
            />
          </div>

          <CuePointList cuePoints={result.cue_points} duration={result.duration} />
        </div>
      ))}
    </div>
  )
}

export default ResultsDisplay

