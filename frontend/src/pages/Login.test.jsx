import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { me, mockApi, renderApp, sessionResponse } from '../test/utils'

async function fillAndSubmit(user, email, password) {
  if (email) await user.type(screen.getByLabelText('Email'), email)
  if (password) await user.type(screen.getByLabelText('Password'), password)
  await user.click(screen.getByRole('button', { name: 'Log in' }))
}

describe('Login page', () => {
  it('shows validation errors and does not call the API', async () => {
    const { fetchMock } = mockApi(() => undefined)
    const user = userEvent.setup()
    renderApp('/login')

    await fillAndSubmit(user)

    expect(screen.getByText('Enter your email.')).toBeInTheDocument()
    expect(screen.getByText('Enter your password.')).toBeInTheDocument()
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('rejects a malformed email', async () => {
    mockApi(() => undefined)
    const user = userEvent.setup()
    renderApp('/login')
    await fillAndSubmit(user, 'not-an-email', 'secret')
    expect(screen.getByText(/Enter a valid email/)).toBeInTheDocument()
  })

  it('logs in, stores the session and opens the dashboard', async () => {
    const { calls } = mockApi(
      (req) =>
        me(req) ??
        (req.path === '/auth/login' ? { json: sessionResponse() } : undefined) ??
        (req.path === '/projects' ? { json: [] } : undefined),
    )
    const user = userEvent.setup()
    renderApp('/login')

    await fillAndSubmit(user, ' test@example.com ', 'password')

    expect(await screen.findByRole('heading', { name: /Hi, Test/ })).toBeInTheDocument()

    const login = calls.find((c) => c.path === '/auth/login')
    expect(login.method).toBe('POST')
    expect(login.body).toEqual({ email: 'test@example.com', password: 'password' })

    const stored = JSON.parse(localStorage.getItem('loomi.session'))
    expect(stored).toMatchObject({ refreshToken: 'refresh-abc', sessionId: 'sess-123' })
    expect(stored.accessToken).toBeTruthy()
    expect(stored.user.name).toBe('Test User')
  })

  it.each([400, 401])('shows a friendly message for HTTP %i', async (status) => {
    mockApi(() => ({ status, json: { detail: 'Invalid login credentials' } }))
    const user = userEvent.setup()
    renderApp('/login')
    await fillAndSubmit(user, 'test@example.com', 'wrong')
    expect(await screen.findByRole('alert')).toHaveTextContent('Email or password is incorrect.')
    expect(localStorage.getItem('loomi.session')).toBeNull()
  })

  it('tells the user when the server is unreachable', async () => {
    const { fetchMock } = mockApi(() => undefined)
    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'))
    const user = userEvent.setup()
    renderApp('/login')
    await fillAndSubmit(user, 'test@example.com', 'password')
    expect(await screen.findByRole('alert')).toHaveTextContent(/Can't reach the server/)
  })

  it('toggles password visibility', async () => {
    mockApi(() => undefined)
    const user = userEvent.setup()
    renderApp('/login')
    const input = screen.getByLabelText('Password')
    expect(input).toHaveAttribute('type', 'password')
    await user.click(screen.getByRole('button', { name: 'Show' }))
    expect(input).toHaveAttribute('type', 'text')
  })
})