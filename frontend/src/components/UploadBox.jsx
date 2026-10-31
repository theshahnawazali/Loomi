import { useRef, useState } from 'react'
import { parseUpload, uploadDataset } from '../api/datasets'
import { useAuth } from '../context/AuthContext'
import { formatSize } from '../lib/format'
import useSessionGuard from '../lib/useSessionGuard'

// Pick (or drop) a CSV and upload it. Calls onUploaded(dataset) when the backend accepts it.
export default function UploadBox({ projectId, onUploaded }) {
  const { token } = useAuth()
  const guard = useSessionGuard()
  const inputRef = useRef(null)

  const [file, setFile] = useState(null)
  const [error, setError] = useState('')
  const [uploading, setUploading] = useState(false)
  const [dragging, setDragging] = useState(false)

  function pick(picked) {
    setError('')
    if (!picked) return
    if (!/\.csv$/i.test(picked.name)) {
      setFile(null)
      setError('Choose a .csv file.')
    } else if (picked.size === 0) {
      setFile(null)
      setError('That file is empty.')
    } else {
      setFile(picked)
    }
  }

  async function upload() {
    setError('')
    setUploading(true)
    try {
      const result = await uploadDataset(token, projectId, file)
      onUploaded(parseUpload(result))
    } catch (err) {
      if (guard(err)) return
      setError(err.message)
    } finally {
      setUploading(false)
    }
  }

  return (
    <div
      className={`dropzone${dragging ? ' drag' : ''}`}
      onDragOver={(e) => {
        e.preventDefault()
        setDragging(true)
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault()
        setDragging(false)
        pick(e.dataTransfer.files[0])
      }}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".csv,text/csv"
        hidden
        aria-label="CSV file"
        onChange={(e) => {
          pick(e.target.files[0])
          e.target.value = '' // allows picking the same file again
        }}
      />

      {file ? (
        <>
          <p className="file-picked">{file.name}</p>
          <p className="muted">{formatSize(file.size / (1024 * 1024))}</p>
        </>
      ) : (
        <>
          <h3>Add a dataset</h3>
          <p>Drop a CSV file here, or choose one from your computer.</p>
        </>
      )}

      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}

      <div className="dropzone-actions">
        <button type="button" className="btn btn-ghost" onClick={() => inputRef.current.click()} disabled={uploading}>
          {file ? 'Choose another file' : 'Choose file'}
        </button>
        {file && (
          <button type="button" className="btn btn-primary" onClick={upload} disabled={uploading}>
            {uploading ? 'Uploading…' : 'Upload'}
          </button>
        )}
      </div>
    </div>
  )
}