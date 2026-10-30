import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { me, mockApi, renderApp, sessionResponse } from '../test/utils'

async function fillAndSubmit(user, { name = 'Test User', email = 'test@example.com', password = 'password' } = {}) {
  if (name) await user.type(screen.getByLabelText('Name'), name)
  if (email) await user.type(screen.getByLabelText('Email'), email)
  if (password) await user.type(screen.getByLabelText('Password'), password)
  await user.click(screen.getByRole('button', { name: 'Create account' }))
}

describe('Signup page', () => {
  it('shows validation errors and does not call the API', async () => {
    const { fetchMock } = mockApi(() => undefined)
    const user = userEvent.setup()
    renderApp('/signup')
    await fillAndSubmit(user, { name: '', email: '', password: '' })
    expect(screen.getByText('Enter your name.')).toBeInTheDocument()
    expect(screen.getByText('Enter your email.')).toBeInTheDocument()
    expect(screen.getByText('Enter your password.')).toBeInTheDocument()
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('requires at least 8 characters for the password', async () => {
    const { fetchMock } = mockApi(() => undefined)
    const user = userEvent.setup()
    renderApp('/signup')
    await fillAndSubmit(user, { password: 'short' })
    expect(screen.getByText('Use at least 8 characters.')).toBeInTheDocument()
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('creates the account and goes to the dashboard when a session comes back', async () => {
    const { calls } = mockApi(
      (req) =>
        me(req) ??
        (req.path === '/auth/signup' ? { json: sessionResponse() } : undefined) ??
        (req.path === '/projects' ? { json: [] } : undefined),
    )
    const user = userEvent.setup()
    renderApp('/signup')
    await fillAndSubmit(user)

    expect(await screen.findByRole('heading', { name: /Hi, Test/ })).toBeInTheDocument()
    const signup = calls.find((c) => c.path === '/auth/signup')
    expect(signup.body).toEqual({ name: 'Test User', email: 'test@example.com', password: 'password' })
    expect(localStorage.getItem('loomi.session')).toBeTruthy()
  })

  it('sends the user to Login with their email when there is no session yet', async () => {
    mockApi((req) => (req.path === '/auth/signup' ? { json: { user: { id: 'u1' }, session: null } } : undefined))
    const user = userEvent.setup()
    renderApp('/signup')
    await fillAndSubmit(user)

    expect(await screen.findByRole('heading', { name: 'Log in' })).toBeInTheDocument()
    expect(screen.getByRole('status')).toHaveTextContent('Account created. Log in to continue.')
    expect(screen.getByLabelText('Email')).toHaveValue('test@example.com')
    expect(localStorage.getItem('loomi.session')).toBeNull()
  })

  it('shows an error on the email field when the email is already registered (409)', async () => {
    mockApi(() => ({ status: 409, json: { detail: 'User already registered' } }))
    const user = userEvent.setup()
    renderApp('/signup')
    await fillAndSubmit(user)
    expect(await screen.findByText('An account with this email already exists.')).toBeInTheDocument()
  })

  it('maps FastAPI 422 field errors onto the form', async () => {
    mockApi(() => ({
      status: 422,
      json: { detail: [{ loc: ['body', 'name'], msg: 'name is too long' }] },
    }))
    const user = userEvent.setup()
    renderApp('/signup')
    await fillAndSubmit(user)
    expect(await screen.findByText('name is too long')).toBeInTheDocument()
  })
})