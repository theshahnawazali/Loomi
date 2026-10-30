import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { createProject, deleteProject, renameProject, setProjectDescription } from '../api/projects'
import { useAuth } from '../context/AuthContext'
import useSessionGuard from '../lib/useSessionGuard'
import { validateProjectName } from '../lib/validate'
import Dialog from './Dialog'
import Field from './Field'

const isDuplicate = (err) => err.status === 409 || /exist/i.test(err.message)
const DUPLICATE_MESSAGE = 'A project with this name already exists.'

/* ---------- Create ---------- */

export function CreateProjectDialog({ open, onClose }) {
  return (
    <Dialog open={open} onClose={onClose} title="New project">
      <CreateForm onClose={onClose} />
    </Dialog>
  )
}

function CreateForm({ onClose }) {
  const { token } = useAuth()
  const navigate = useNavigate()
  const guard = useSessionGuard()

  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [nameError, setNameError] = useState('')
  const [formError, setFormError] = useState('')
  const [saving, setSaving] = useState(false)

  async function onSubmit(e) {
    e.preventDefault()
    setFormError('')
    const problem = validateProjectName(name)
    setNameError(problem)
    if (problem) return

    setSaving(true)
    try {
      const data = await createProject(token, { name: name.trim(), description: description.trim() })
      navigate(`/projects/${data.project_id}`)
    } catch (err) {
      if (guard(err)) return
      if (isDuplicate(err)) setNameError(DUPLICATE_MESSAGE)
      else setFormError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <>
      {formError && <div className="alert alert-error" role="alert">{formError}</div>}
      <form className="form" onSubmit={onSubmit} noValidate>
        <Field
          label="Project name"
          name="projectName"
          value={name}
          onChange={(e) => setName(e.target.value)}
          error={nameError}
          autoFocus
        />
        <Field
          label="Description (optional)"
          name="description"
          multiline
          value={description}
          onChange={(e) => setDescription(e.target.value)}
        />
        <div className="dialog-actions">
          <button type="button" className="btn btn-ghost" onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className="btn btn-primary" disabled={saving}>
            {saving ? 'Creating…' : 'Create project'}
          </button>
        </div>
      </form>
    </>
  )
}

/* ---------- Edit ---------- */

export function EditProjectDialog({ open, project, onClose, onSaved }) {
  return (
    <Dialog open={open} onClose={onClose} title="Edit project">
      {project && <EditForm project={project} onClose={onClose} onSaved={onSaved} />}
    </Dialog>
  )
}

function EditForm({ project, onClose, onSaved }) {
  const { token } = useAuth()
  const guard = useSessionGuard()

  const [name, setName] = useState(project.name)
  const [description, setDescription] = useState(project.description)
  const [nameError, setNameError] = useState('')
  const [formError, setFormError] = useState('')
  const [saving, setSaving] = useState(false)

  const nameChanged = name.trim() !== project.name
  const descriptionChanged = description.trim() !== project.description

  async function onSubmit(e) {
    e.preventDefault()
    setFormError('')
    const problem = nameChanged ? validateProjectName(name) : ''
    setNameError(problem)
    if (problem) return

    setSaving(true)
    let savedSomething = false
    try {
      // Two separate endpoints, so only call the ones that changed.
      if (nameChanged) {
        await renameProject(token, project.id, name.trim())
        savedSomething = true
      }
      if (descriptionChanged) {
        await setProjectDescription(token, project.id, description.trim())
        savedSomething = true
      }
      onSaved()
      onClose()
    } catch (err) {
      if (savedSomething) onSaved() // the first call went through; keep the page in sync
      if (guard(err)) return
      if (isDuplicate(err)) setNameError(DUPLICATE_MESSAGE)
      else setFormError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <>
      {formError && <div className="alert alert-error" role="alert">{formError}</div>}
      <form className="form" onSubmit={onSubmit} noValidate>
        <Field
          label="Project name"
          name="projectName"
          value={name}
          onChange={(e) => setName(e.target.value)}
          error={nameError}
        />
        <Field
          label="Description"
          name="description"
          multiline
          value={description}
          onChange={(e) => setDescription(e.target.value)}
        />
        <div className="dialog-actions">
          <button type="button" className="btn btn-ghost" onClick={onClose}>
            Cancel
          </button>
          <button
            type="submit"
            className="btn btn-primary"
            disabled={saving || !(nameChanged || descriptionChanged)}
          >
            {saving ? 'Saving…' : 'Save changes'}
          </button>
        </div>
      </form>
    </>
  )
}

/* ---------- Delete ---------- */

export function DeleteProjectDialog({ open, project, onClose }) {
  return (
    <Dialog open={open} onClose={onClose} title="Delete this project?">
      {project && <DeleteForm project={project} onClose={onClose} />}
    </Dialog>
  )
}

function DeleteForm({ project, onClose }) {
  const { token } = useAuth()
  const navigate = useNavigate()
  const guard = useSessionGuard()
  const [error, setError] = useState('')
  const [deleting, setDeleting] = useState(false)

  async function onDelete() {
    setError('')
    setDeleting(true)
    try {
      await deleteProject(token, project.id)
      navigate('/dashboard', { replace: true, state: { notice: `Deleted “${project.name}”.` } })
    } catch (err) {
      if (guard(err)) return
      setError(err.message)
      setDeleting(false)
    }
  }

  return (
    <>
      <p className="dialog-text">
        <strong>{project.name}</strong> and everything in it will be removed. This can’t be undone.
      </p>
      {error && <div className="alert alert-error" role="alert">{error}</div>}
      <div className="dialog-actions">
        <button type="button" className="btn btn-ghost" onClick={onClose} disabled={deleting}>
          Cancel
        </button>
        <button type="button" className="btn btn-danger" onClick={onDelete} disabled={deleting}>
          {deleting ? 'Deleting…' : 'Delete project'}
        </button>
      </div>
    </>
  )
}