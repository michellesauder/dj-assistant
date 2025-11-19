import { CuePoint } from '@/types'
import styles from './CuePointList.module.css'

interface CuePointListProps {
  cuePoints: CuePoint[]
  duration: number
}

const CuePointList = ({ cuePoints, duration }: CuePointListProps) => {
  const formatTime = (seconds: number): string => {
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    const ms = Math.floor((seconds % 1) * 100)
    return `${mins}:${secs.toString().padStart(2, '0')}.${ms.toString().padStart(2, '0')}`
  }

  const getTypeColor = (type: string): string => {
    const colors: { [key: string]: string } = {
      intro: '#4CAF50',
      phrase: '#2196F3',
      drop: '#FF5722',
      breakdown: '#FF9800',
      outro: '#9C27B0',
      other: '#757575',
    }
    return colors[type] || colors.other
  }

  const getPositionPercentage = (position: number): number => {
    return (position / duration) * 100
  }

  return (
    <div className={styles.cuePointsContainer}>
      <h4 className={styles.cuePointsTitle}>Generated Cue Points</h4>
      
      {cuePoints.length === 0 ? (
        <p className={styles.noCuePoints}>No cue points detected for this track.</p>
      ) : (
        <>
          {/* Timeline visualization */}
          <div className={styles.timelineContainer}>
            <div className={styles.timeline}>
              {cuePoints.map((cue, index) => (
                <div
                  key={index}
                  className={styles.timelineMarker}
                  style={{
                    left: `${getPositionPercentage(cue.position)}%`,
                    backgroundColor: getTypeColor(cue.type),
                  }}
                  title={`${cue.label} - ${formatTime(cue.position)}`}
                />
              ))}
            </div>
          </div>

          {/* Cue point list */}
          <div className={styles.cuePointsList}>
            {cuePoints.map((cue, index) => (
              <div key={index} className={styles.cuePointItem}>
                <div 
                  className={styles.cuePointIndicator} 
                  style={{ backgroundColor: getTypeColor(cue.type) }} 
                />
                <div className={styles.cuePointInfo}>
                  <div className={styles.cuePointHeader}>
                    <span className={styles.cuePointLabel}>{cue.label}</span>
                    <span className={styles.cuePointTime}>{formatTime(cue.position)}</span>
                  </div>
                  <span className={styles.cuePointType}>{cue.type}</span>
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  )
}

export default CuePointList

