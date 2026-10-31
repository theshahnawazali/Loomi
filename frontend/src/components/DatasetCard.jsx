import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { forgetDatasetId, getDatasetInfo, getPreview, recallDatasetId } from '../api/datasets'
import { useAuth } from '../context/AuthContext'
import useSessionGuard from '../lib/useSessionGuard'

const isNoDataset = (err) => err.status === 404 || /no dataset found/i.test(err.message || '')

// Card on the project page. Checks whether the project already has a dataset, so the button
// says "Upload dataset" or "Open dataset". The dataset page itself does the real work.
//   1. dataset id known (from the backend, or remembered after an upload in this browser):
//      GET /datasets/{id} -> "No dataset found with this dataset id." means upload, otherwise it exists.
//   2. id not known: fall back to GET /datasets/{project_id}/preview.
export default function DatasetCard({ projectId, datasetId = null }) {
  const { token } = useAuth()
  const guard = useSessionGuard()
  const [status, setStatus] = useState('loading') // loading | none | exists | unknown

  useEffect(() => {
    let active = true
    const id = datasetId ?? recallDatasetId(projectId)

    const check = id
      ? getDatasetInfo(token, id).then(() => 'exists')
      : getPreview(token, projectId).then((rows) => (Array.isArray(rows) && rows.length ? 'exists' : 'none'))

    check
      .then((result) => active && setStatus(result))
      .catch((err) => {
        if (!active || guard(err)) return
        if (isNoDataset(err)) {
          if (id) forgetDatasetId(projectId) // stale id
          setStatus('none')
        } else {
          setStatus('unknown') // e.g. rate limit: we can't tell, so stay neutral
        }
      })
    return () => {
      active = false
    }
  }, [token, projectId, datasetId, guard])

  const text = {
    loading: 'Checking for a dataset…',
    none: 'No dataset yet. Upload the CSV this project will learn from.',
    exists: 'See the rows and columns, and choose what the model should predict.',
    unknown: 'Upload the CSV this project will learn from, or see what you have already added.',
  }[status]

  return (
    <section className="link-card" aria-labelledby="dataset-card-title">
      <div>
        <h2 id="dataset-card-title">Dataset</h2>
        <p role={status === 'loading' ? 'status' : undefined}>{text}</p>
      </div>
      {status !== 'loading' && (
        <Link to={`/projects/${projectId}/dataset`} className="btn btn-primary">
          {status === 'none' ? 'Upload dataset' : 'Open dataset'}
        </Link>
      )}
    </section>
  )
}