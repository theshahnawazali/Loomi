import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { listProjects, parseProject } from '../api/projects'
import { CreateProjectDialog } from '../components/ProjectDialogs'
import { useAuth } from '../context/AuthContext'
import { formatDate } from '../lib/format'
import { firstName } from '../lib/displayName'
import useSessionGuard from '../lib/useSessionGuard'
import useTitle from '../lib/useTitle'

const PAGE_SIZE = 20

export default function Dashboard() {
  useTitle('Projects')
  const { user, token } = useAuth()
  const guard = useSessionGuard()
  const notice = useLocation().state?.notice

  const [state, setState] = useState({ status: 'loading', projects: [], error: '' })
  const [query, setQuery] = useState('')
  const [limit, setLimit] = useState(PAGE_SIZE)
  const [creating, setCreating] = useState(false)

  const load = useCallback(async () => {
    setState((s) => ({ ...s, status: 'loading' }))
    try {
      const data = await listProjects(token)
      const projects = (Array.isArray(data) ? data : [])
        .map(parseProject)
        .sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt)) // newest first
      setState({ status: 'ready', projects, error: '' })
    } catch (err) {
      if (guard(err)) return
      setState({ status: 'error', projects: [], error: err.message })
    }
  }, [token, guard])

  useEffect(() => {
    load()
  }, [load])

  const matches = useMemo(() => {
    const q = query.trim().toLowerCase()
    if (!q) return state.projects
    return state.projects.filter(
      (p) => p.name.toLowerCase().includes(q) || p.description.toLowerCase().includes(q),
    )
  }, [state.projects, query])

  const total = state.projects.length
  const visible = matches.slice(0, limit)

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Hi, {firstName(user)}</h1>
          <p>
            {state.status === 'ready'
              ? total === 0
                ? 'Your projects live here.'
                : `${total} ${total === 1 ? 'project' : 'projects'}`
              : 'Your projects live here.'}
          </p>
        </div>
        <button type="button" className="btn btn-primary" onClick={() => setCreating(true)}>
          New project
        </button>
      </div>

      {notice && <div className="alert alert-ok" role="status">{notice}</div>}

      {state.status === 'loading' && (
        <p className="state-text" role="status">
          Loading projects…
        </p>
      )}

      {state.status === 'error' && (
        <div className="alert alert-error" role="alert">
          <p>{state.error}</p>
          <button type="button" className="btn btn-ghost btn-sm" onClick={load}>
            Try again
          </button>
        </div>
      )}

      {state.status === 'ready' && total === 0 && (
        <section className="empty">
          <svg width="120" height="72" viewBox="0 0 120 72" aria-hidden="true">
            <defs>
              <pattern id="empty-cloth" width="12" height="12" patternUnits="userSpaceOnUse">
                <path d="M12 0H0V12" fill="none" stroke="#26327F" strokeOpacity=".18" />
              </pattern>
            </defs>
            <rect width="120" height="72" rx="10" fill="url(#empty-cloth)" />
            <path
              d="M8 52C32 52 32 20 60 20S88 36 112 36"
              fill="none"
              stroke="#C4364A"
              strokeWidth="3.5"
              strokeLinecap="round"
            />
          </svg>
          <h2>No projects yet</h2>
          <p>A project holds a dataset and every model you train on it.</p>
          <button type="button" className="btn btn-primary" onClick={() => setCreating(true)}>
            Create your first project
          </button>
        </section>
      )}

      {state.status === 'ready' && total > 0 && (
        <>
          <div className="toolbar">
            <input
              className="input search"
              type="search"
              placeholder="Search projects"
              aria-label="Search projects"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value)
                setLimit(PAGE_SIZE)
              }}
            />
            {query.trim() && (
              <span className="toolbar-count">
                {matches.length} of {total}
              </span>
            )}
          </div>

          {matches.length === 0 ? (
            <p className="state-text">No projects match “{query.trim()}”.</p>
          ) : (
            <ul className="project-list">
              {visible.map((p) => (
                <li key={p.id}>
                  <Link className="project-row" to={`/projects/${p.id}`}>
                    <span className="project-main">
                      <span className="project-name">{p.name}</span>
                      {p.description && <span className="project-desc">{p.description}</span>}
                    </span>
                    <span className="project-date">{formatDate(p.createdAt)}</span>
                  </Link>
                </li>
              ))}
            </ul>
          )}

          {matches.length > visible.length && (
            <div className="more">
              <button type="button" className="btn btn-ghost" onClick={() => setLimit((n) => n + PAGE_SIZE)}>
                Show more ({matches.length - visible.length} left)
              </button>
            </div>
          )}
        </>
      )}

      <CreateProjectDialog open={creating} onClose={() => setCreating(false)} />
    </>
  )
}