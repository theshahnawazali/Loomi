import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { parseUser, updateMe } from '../api/auth'
import { useAuth } from '../context/AuthContext'
import { validateEmail, validateName } from '../lib/validate'
import Field from './Field'

export default function EditProfileDialog({ open, onClose }) {
  const ref = useRef(null)
  const navigate = useNavigate()
  const { user, token, updateUser, signOut } = useAuth()

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [errors, setErrors] = useState({})
  const [formError, setFormError] = useState('')
  const [notice, setNotice] = useState('')
  const [saving, setSaving] = useState(false)

  // Native <dialog>: focus trap, Esc to close and backdrop come for free.
  useEffect(() => {
    const dialog = ref.current
    if (!dialog) return
    if (open && !dialog.open) {
      setName(user?.name ?? '')
      setEmail(user?.email ?? '')
      setErrors({})
      setFormError('')
      setNotice('')
      dialog.showModal()
    } else if (!open && dialog.open) {
      dialog.close()
    }
  }, [open]) // eslint-disable-line react-hooks/exhaustive-deps

  const nameChanged = name.trim() !== (user?.name ?? '')
  const emailChanged = email.trim().toLowerCase() !== (user?.email ?? '').toLowerCase()
  const dirty = nameChanged || emailChanged

  async function onSubmit(e) {
    e.preventDefault()
    setFormError('')
    setNotice('')

    const next = {
      name: nameChanged ? validateName(name) : '',
      email: emailChanged ? validateEmail(email) : '',
    }
    setErrors(next)
    if (next.name || next.email) return

    const body = {}
    if (nameChanged) body.name = name.trim()
    if (emailChanged) body.email = email.trim()

    setSaving(true)
    try {
      const data = await updateMe(token, body)
      const updated = data?.user
        ? parseUser(data.user)
        : { ...user, ...(body.name ? { name: body.name } : {}) }
      updateUser(updated)

      if (emailChanged && updated.pendingEmail) {
        // Supabase keeps the old email until the new one is confirmed.
        setNotice(`We sent a confirmation link to ${updated.pendingEmail}. Your email changes once you confirm it.`)
        setEmail(updated.email ?? '')
      } else {
        onClose()
      }
    } catch (err) {
      if (err.status === 401) {
        signOut()
        navigate('/login', { replace: true })
        return
      }
      setFormError(err.message)
      setErrors((prev) => ({ ...prev, ...err.fields }))
    } finally {
      setSaving(false)
    }
  }

  return (
    <dialog ref={ref} className="dialog" onClose={onClose} aria-labelledby="edit-profile-title">
      <h2 id="edit-profile-title">Edit profile</h2>

      {notice && <div className="alert alert-ok" role="status">{notice}</div>}
      {formError && <div className="alert alert-error" role="alert">{formError}</div>}

      <form className="form" onSubmit={onSubmit} noValidate>
        <Field
          label="Name"
          name="name"
          autoComplete="name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          error={errors.name}
        />
        <Field
          label="Email"
          type="email"
          name="email"
          autoComplete="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          error={errors.email}
          hint="We may ask you to confirm a new address."
        />
        <div className="dialog-actions">
          <button type="button" className="btn btn-ghost" onClick={onClose}>
            {notice ? 'Close' : 'Cancel'}
          </button>
          <button type="submit" className="btn btn-primary" disabled={!dirty || saving}>
            {saving ? 'Saving…' : 'Save changes'}
          </button>
        </div>
      </form>
    </dialog>
  )
}