import { useState } from 'react'
import { deleteDataset, forgetDatasetId } from '../api/datasets'
import { useAuth } from '../context/AuthContext'
import useSessionGuard from '../lib/useSessionGuard'
import Dialog from './Dialog'

export default function DeleteDatasetDialog({ open, dataset, projectId, onClose, onDeleted }) {
  return (
    <Dialog open={open} onClose={onClose} title="Delete this dataset?">
      {dataset && <DeleteForm dataset={dataset} projectId={projectId} onClose={onClose} onDeleted={onDeleted} />}
    </Dialog>
  )
}

function DeleteForm({ dataset, projectId, onClose, onDeleted }) {
  const { token } = useAuth()
  const guard = useSessionGuard()
  const [error, setError] = useState('')
  const [deleting, setDeleting] = useState(false)

  async function onDelete() {
    setError('')
    setDeleting(true)
    try {
      await deleteDataset(token, dataset.id)
      forgetDatasetId(projectId)
      onDeleted()
    } catch (err) {
      if (guard(err)) return
      setError(err.message)
      setDeleting(false)
    }
  }

  return (
    <>
      <p className="dialog-text">
        <strong>{dataset.name}</strong> and its column settings will be removed. You can upload a new file afterwards.
      </p>
      {error && (
        <div className="alert alert-error" role="alert">
          {error}
        </div>
      )}
      <div className="dialog-actions">
        <button type="button" className="btn btn-ghost" onClick={onClose} disabled={deleting}>
          Cancel
        </button>
        <button type="button" className="btn btn-danger" onClick={onDelete} disabled={deleting}>
          {deleting ? 'Deleting…' : 'Delete dataset'}
        </button>
      </div>
    </>
  )
}