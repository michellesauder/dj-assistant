import { useState, useRef } from 'react'
import styles from './FileUpload.module.css'

interface FileUploadProps {
  onAnalyzeSingle: (file: File) => void
  onAnalyzeBatch: (files: File[]) => void
  loading: boolean
}

const FileUpload = ({ onAnalyzeSingle, onAnalyzeBatch, loading }: FileUploadProps) => {
  const [dragActive, setDragActive] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const files = Array.from(e.dataTransfer.files)
      if (files.length === 1) {
        onAnalyzeSingle(files[0])
      } else {
        onAnalyzeBatch(files)
      }
    }
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault()
    if (e.target.files && e.target.files.length > 0) {
      const files = Array.from(e.target.files)
      if (files.length === 1) {
        onAnalyzeSingle(files[0])
      } else {
        onAnalyzeBatch(files)
      }
    }
  }

  const onButtonClick = () => {
    fileInputRef.current?.click()
  }

  return (
    <div className={styles.fileUploadContainer}>
      <div
        className={`${styles.dropzone} ${dragActive ? styles.dragActive : ''} ${loading ? styles.loading : ''}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept="audio/*"
          onChange={handleChange}
          style={{ display: 'none' }}
        />
        
        <div className={styles.dropzoneContent}>
          {loading ? (
            <div className={styles.loadingSpinner}>
              <div className={styles.spinner}></div>
              <p>Analyzing track(s)...</p>
            </div>
          ) : (
            <>
              <div className={styles.uploadIcon}>🎵</div>
              <h3>Drop audio files here or click to browse</h3>
              <p>Supports MP3, WAV, FLAC, M4A, and more</p>
              <p className={styles.hint}>Single file or batch upload supported</p>
              <button onClick={onButtonClick} className={styles.uploadButton}>
                Choose Files
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  )
}

export default FileUpload

