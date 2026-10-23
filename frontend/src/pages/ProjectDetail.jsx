import { useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { getProject, parseProject } from '../api/projects'
import { DeleteProjectDialog, EditProjectDialog } from '../components/ProjectDialogs'
import { useAuth } from '../context/AuthContext'
import { formatDateTime } from '../lib/format'
import useSessionGuard from '../lib/useSessionGuard'
import useTitle from '../lib/useTitle'

export default function ProjectDetail() {
  const { projectId } = useParams()
  const { token } = useAuth()
  const guard = useSessionGuard()

  const [state, setState] = useState({ status: 'loading', project: null, error: '' })
  const [editing, setEditing] = useState(false)
  const [deleting, setDeleting] = useState(false)

  const { project } = state
  useTitle(project?.name || 'Project')

  const load = useCallback(
    async ({ silent = false } = {}) => {
      if (!silent) setState({ status: 'loading', project: null, error: '' })
      try {
        const data = await getProject(token, projectId)
        setState({ status: 'ready', project: parseProject(data), error: '' })
      } catch (err) {
        if (guard(err)) return
        // 404 (or 422 for a malformed id) means there is no such project for this user.
        const missing = err.status === 404 || err.status === 422
        setState({ status: missing ? 'missing' : 'error', project: null, error: err.message })
      }
    },
    [token, projectId, guard],
  )

  useEffect(() => {
    load()
  }, [load])

  return (
    <>
      <Link className="back-link" to="/dashboard">
        All projects
      </Link>

      {state.status === 'loading' && (
        <p className="state-text" role="status">
          Loading project…
        </p>
      )}

      {state.status === 'missing' && (
        <section className="empty">
          <h2>Project not found</h2>
          <p>It may have been deleted, or the link is wrong.</p>
          <Link to="/dashboard" className="btn btn-primary">
            Back to projects
          </Link>
        </section>
      )}

      {state.status === 'error' && (
        <div className="alert alert-error" role="alert">
          <p>{state.error}</p>
          <button type="button" className="btn btn-ghost btn-sm" onClick={() => load()}>
            Try again
          </button>
        </div>
      )}

      {state.status === 'ready' && (
        <>
          <div className="page-head detail-head">
            <div>
              <h1 className="detail-title">{project.name}</h1>
              {project.description ? (
                <p className="detail-desc">{project.description}</p>
              ) : (
                <p className="detail-desc muted">No description yet.</p>
              )}
            </div>
            <div className="head-actions">
              <button type="button" className="btn btn-ghost" onClick={() => setEditing(true)}>
                Edit
              </button>
              <button type="button" className="btn btn-ghost btn-danger-text" onClick={() => setDeleting(true)}>
                Delete
              </button>
            </div>
          </div>

          <dl className="meta">
            <div>
              <dt>Created</dt>
              <dd>{formatDateTime(project.createdAt)}</dd>
            </div>
            <div>
              <dt>Last edited</dt>
              <dd>{project.updatedAt ? formatDateTime(project.updatedAt) : 'Not edited yet'}</dd>
            </div>
          </dl>

          <section className="empty">
            <h2>Nothing in this project yet</h2>
            <p>Datasets and trained models for this project will appear here.</p>
          </section>

          <EditProjectDialog
            open={editing}
            project={project}
            onClose={() => setEditing(false)}
            onSaved={() => load({ silent: true })}
          />
          <DeleteProjectDialog open={deleting} project={project} onClose={() => setDeleting(false)} />
        </>
      )}
    </>
  )
}