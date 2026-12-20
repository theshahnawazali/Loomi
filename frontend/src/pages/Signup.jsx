import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { parseSession, signup } from '../api/auth'
import AuthShell from '../components/AuthShell'
import Field from '../components/Field'
import { useAuth } from '../context/AuthContext'
import { validateEmail, validateName, validatePassword } from '../lib/validate'
import useTitle from '../lib/useTitle'

export default function Signup() {
  useTitle('Create account')
  const navigate = useNavigate()
  const { signIn } = useAuth()

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [errors, setErrors] = useState({})
  const [formError, setFormError] = useState('')
  const [loading, setLoading] = useState(false)

  async function onSubmit(e) {
    e.preventDefault()
    setFormError('')

    const next = {
      name: validateName(name),
      email: validateEmail(email),
      password: validatePassword(password, { strict: true }),
    }
    setErrors(next)
    if (next.name || next.email || next.password) return

    setLoading(true)
    try {
      const payload = { name: name.trim(), email: email.trim(), password }
      const data = await signup(payload)

      // No session in the response (e.g. email confirmation pending) -> send to Login.
      const session = parseSession(data)
      if (session) {
        signIn(session)
        navigate('/dashboard', { replace: true })
      } else {
        navigate('/login', {
          replace: true,
          state: { notice: 'Account created. Log in to continue.', email: payload.email },
        })
      }
    } catch (err) {
      if (err.status === 409) {
        setErrors({ email: 'An account with this email already exists.' })
      } else {
        setFormError(err.message)
        setErrors((prev) => ({ ...prev, ...err.fields }))
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <AuthShell>
      <h1>Create your account</h1>
      <p className="sub">It takes a minute. No credit card.</p>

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
        />
        <Field
          label="Password"
          type="password"
          name="password"
          autoComplete="new-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          error={errors.password}
          hint="At least 8 characters."
        />
        <button className="btn btn-primary btn-block" type="submit" disabled={loading}>
          {loading ? 'Creating account…' : 'Create account'}
        </button>
      </form>

      <p className="auth-switch">
        Already have an account? <Link to="/login">Log in</Link>
      </p>
    </AuthShell>
  )
}