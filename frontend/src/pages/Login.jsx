import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { login, parseSession } from '../api/auth'
import AuthShell from '../components/AuthShell'
import Field from '../components/Field'
import { useAuth } from '../context/AuthContext'
import { validateEmail, validatePassword } from '../lib/validate'
import useTitle from '../lib/useTitle'

export default function Login() {
  useTitle('Log in')
  const navigate = useNavigate()
  const location = useLocation()
  const { signIn } = useAuth()

  const [email, setEmail] = useState(location.state?.email ?? '')
  const [password, setPassword] = useState('')
  const [errors, setErrors] = useState({})
  const [formError, setFormError] = useState('')
  const [loading, setLoading] = useState(false)

  const notice = location.state?.notice

  async function onSubmit(e) {
    e.preventDefault()
    setFormError('')

    const next = {
      email: validateEmail(email),
      password: validatePassword(password),
    }
    setErrors(next)
    if (next.email || next.password) return

    setLoading(true)
    try {
      const data = await login({ email: email.trim(), password })
      const session = parseSession(data)
      if (!session) throw new Error('The server did not return a session.')

      signIn(session)
      navigate(location.state?.from || '/dashboard', { replace: true })
    } catch (err) {
      if (err.status === 401 || err.status === 400) {
        setFormError('Email or password is incorrect.')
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
      <h1>Log in</h1>
      <p className="sub">Welcome back. Pick up where you left off.</p>

      {notice && <div className="alert alert-ok" role="status">{notice}</div>}
      {formError && <div className="alert alert-error" role="alert">{formError}</div>}

      <form className="form" onSubmit={onSubmit} noValidate>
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
          autoComplete="current-password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          error={errors.password}
        />
        <button className="btn btn-primary btn-block" type="submit" disabled={loading}>
          {loading ? 'Logging in…' : 'Log in'}
        </button>
      </form>

      <p className="auth-switch">
        New to Loomi? <Link to="/signup">Create an account</Link>
      </p>
    </AuthShell>
  )
}