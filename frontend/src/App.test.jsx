import { screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { me, mockApi, renderApp, signIn } from './test/utils'

describe('route protection', () => {
  it('sends a signed-out visitor from /dashboard to Login', async () => {
    mockApi(() => undefined)
    renderApp('/dashboard')
    expect(await screen.findByRole('heading', { name: 'Log in' })).toBeInTheDocument()
  })

  it('sends a signed-out visitor from a project page to Login', async () => {
    mockApi(() => undefined)
    renderApp('/projects/p1')
    expect(await screen.findByRole('heading', { name: 'Log in' })).toBeInTheDocument()
  })

  it('sends a signed-in user away from Login and Signup', async () => {
    signIn()
    mockApi((req) => me(req) ?? (req.path === '/projects' ? { json: [] } : undefined))
    renderApp('/login')
    expect(await screen.findByRole('heading', { name: /Hi, Test/ })).toBeInTheDocument()
  })

  it('shows the Home page to everyone', () => {
    mockApi(() => undefined)
    renderApp('/')
    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent(/Train a model/)
  })

  it('redirects unknown URLs to Home', () => {
    mockApi(() => undefined)
    renderApp('/nope')
    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent(/Train a model/)
  })
})