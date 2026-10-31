import { useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  forgetDatasetId,
  getDatasetInfo,
  getPreview,
  parseDatasetInfo,
  recallDatasetId,
  rememberDatasetId,
} from '../api/datasets'
import { getProject, parseProject } from '../api/projects'
import ColumnsPanel from '../components/ColumnsPanel'
import DatasetRows from '../components/DatasetRows'
import DeleteDatasetDialog from '../components/DeleteDatasetDialog'
import UploadBox from '../components/UploadBox'
import { useAuth } from '../context/AuthContext'
import { formatNumber, formatSize } from '../lib/format'
import useSessionGuard from '../lib/useSessionGuard'
import useTitle from '../lib/useTitle'

/* Loads what the page needs: the first rows, and (when the id is known) the dataset's summary.
   A project without a dataset answers 404 on the preview. */
async function loadDataset(token, projectId, datasetId, known) {
  let preview
  try {
    preview = await getPreview(token, projectId)
  } catch (err) {
    if (err.status === 404) return { dataset: null, preview: [] }
    throw err
  }
  if (!Array.isArray(preview) || preview.length === 0) return { dataset: null, preview: [] }
  if (known) return { dataset: known, preview }

  const id = datasetId ?? recallDatasetId(projectId)
  if (!id) return { dataset: null, preview }
  try {
    return { dataset: parseDatasetInfo(await getDatasetInfo(token, id)), preview }
  } catch (err) {
    if (err.status === 401 || err.status === 429) throw err
    forgetDatasetId(projectId) // stale id; keep showing the rows
    return { dataset: null, preview }
  }
}

const LOADING = { status: 'loading', project: null, dataset: null, preview: [], error: '' }

export default function ProjectDataset() {
  const { projectId } = useParams()
  const { token } = useAuth()
  const guard = useSessionGuard()

  // status: loading | missing | error | empty (no dataset yet) | ready
  const [state, setState] = useState(LOADING)
  const [deleting, setDeleting] = useState(false)

  const { status, project, dataset, preview, error } = state
  useTitle(project ? `Dataset · ${project.name}` : 'Dataset')

  const load = useCallback(
    async (known = null) => {
      setState((s) => ({ ...s, status: 'loading', error: '' }))
      try {
        const project = parseProject(await getProject(token, projectId))
        const { dataset, preview } = await loadDataset(token, projectId, project.datasetId, known)
        setState({ status: preview.length ? 'ready' : 'empty', project, dataset, preview, error: '' })
      } catch (err) {
        if (guard(err)) return
        // 404 (or 422 for a malformed id) means there is no such project for this user.
        const missing = err.status === 404 || err.status === 422
        setState({ ...LOADING, status: missing ? 'missing' : 'error', error: err.message })
      }
    },
    [token, projectId, guard],
  )

  useEffect(() => {
    load()
  }, [load])

  const showHeader = status === 'empty' || status === 'ready'

  return (
    <>
      <Link className="back-link" to={project ? `/projects/${project.id}` : '/dashboard'}>
        {project ? `Back to ${project.name}` : 'All projects'}
      </Link>

      {status === 'loading' && (
        <p className="state-text" role="status">
          Loading dataset…
        </p>
      )}

      {status === 'missing' && (
        <section className="empty">
          <h2>Project not found</h2>
          <p>It may have been deleted, or the link is wrong.</p>
          <Link to="/dashboard" className="btn btn-primary">
            Back to projects
          </Link>
        </section>
      )}

      {status === 'error' && (
        <div className="alert alert-error" role="alert">
          <p>{error}</p>
          <button type="button" className="btn btn-ghost btn-sm" onClick={() => load()}>
            Try again
          </button>
        </div>
      )}

      {showHeader && (
        <div className="page-head">
          <div>
            <h1>Dataset</h1>
            <p>{status === 'ready' && dataset?.name ? dataset.name : 'The CSV file this project will learn from.'}</p>
          </div>
          {status === 'ready' && dataset && (
            <button type="button" className="btn btn-ghost btn-danger-text" onClick={() => setDeleting(true)}>
              Delete dataset
            </button>
          )}
        </div>
      )}

      {status === 'empty' && (
        <UploadBox
          projectId={projectId}
          onUploaded={(uploaded) => {
            rememberDatasetId(projectId, uploaded.id)
            load(uploaded)
          }}
        />
      )}

      {status === 'ready' && (
        <>
          {dataset && (
            <dl className="meta">
              <div>
                <dt>Rows</dt>
                <dd>{formatNumber(dataset.rows)}</dd>
              </div>
              <div>
                <dt>Columns</dt>
                <dd>{formatNumber(dataset.columns)}</dd>
              </div>
              {formatSize(dataset.sizeMb) && (
                <div>
                  <dt>Size</dt>
                  <dd>{formatSize(dataset.sizeMb)}</dd>
                </div>
              )}
            </dl>
          )}

          <DatasetRows projectId={projectId} preview={preview} total={dataset?.rows} />

          {dataset ? (
            <ColumnsPanel datasetId={dataset.id} />
          ) : (
            <p className="state-text">Column details are not available for this dataset yet.</p>
          )}

          <DeleteDatasetDialog
            open={deleting}
            dataset={dataset}
            projectId={projectId}
            onClose={() => setDeleting(false)}
            onDeleted={() => {
              setDeleting(false)
              setState((s) => ({ ...s, status: 'empty', dataset: null, preview: [] }))
            }}
          />
        </>
      )}
    </>
  )
}