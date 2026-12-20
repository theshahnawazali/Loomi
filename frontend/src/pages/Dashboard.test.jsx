import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { makeProject, me, mockApi, renderApp, signIn } from '../test/utils'

const projects = [makeProject(1), makeProject(3), makeProject(2)]

// me + list handler; extra handlers can be chained in front.
const api = (extra = () => undefined, list = projects) => (req) =>
  extra(req) ?? me(req) ?? (req.method === 'GET' && req.path === '/projects' ? { json: list } : undefined)

describe('Dashboard (project list)', () => {
  it('lists projects newest first with a count, sending the Bearer token', async () => {
    signIn()
    const { calls } = mockApi(api())
    renderApp('/dashboard')

    const rows = await screen.findAllByRole('link', { name: /project_/ })
    expect(rows.map((r) => within(r).getByText(/^project_/).textContent)).toEqual([
      'project_3',
      'project_2',
      'project_1',
    ])
    expect(screen.getByText('3 projects')).toBeInTheDocument()
    expect(calls.find((c) => c.path === '/projects').headers.Authorization).toBe('Bearer token-abc')
  })

  it('links each row to its project page', async () => {
    signIn()
    mockApi(api())
    renderApp('/dashboard')
    const row = await screen.findByRole('link', { name: /project_2/ })
    expect(row).toHaveAttribute('href', '/projects/p2')
  })

  it('filters by name or description and shows a no-match message', async () => {
    signIn()
    mockApi(api())
    const user = userEvent.setup()
    renderApp('/dashboard')
    await screen.findByText('project_1')

    await user.type(screen.getByRole('searchbox', { name: 'Search projects' }), 'NOTES 3')
    expect(screen.getByText('project_3')).toBeInTheDocument()
    expect(screen.queryByText('project_1')).not.toBeInTheDocument()
    expect(screen.getByText('1 of 3')).toBeInTheDocument()

    await user.clear(screen.getByRole('searchbox'))
    await user.type(screen.getByRole('searchbox'), 'zzz')
    expect(screen.getByText(/No projects match/)).toBeInTheDocument()
  })

  it('shows 20 at a time and loads more on request', async () => {
    signIn()
    const many = Array.from({ length: 45 }, (_, i) => makeProject(i + 1, { id: `m${i}`, project_name: `many_${i}` }))
    mockApi(api(() => undefined, many))
    const user = userEvent.setup()
    renderApp('/dashboard')

    await screen.findByText('45 projects')
    expect(screen.getAllByRole('link', { name: /many_/ })).toHaveLength(20)
    await user.click(screen.getByRole('button', { name: /Show more \(25 left\)/ }))
    expect(screen.getAllByRole('link', { name: /many_/ })).toHaveLength(40)
  })

  it('shows an empty state with a way to create the first project', async () => {
    signIn()
    mockApi(api(() => undefined, []))
    renderApp('/dashboard')
    expect(await screen.findByRole('heading', { name: 'No projects yet' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Create your first project' })).toBeInTheDocument()
  })

  it('shows the error and retries', async () => {
    signIn()
    let fail = true
    mockApi((req) => {
      if (req.path === '/projects' && fail) return { status: 500, json: { detail: 'Database is down' } }
      return api()(req)
    })
    const user = userEvent.setup()
    renderApp('/dashboard')

    expect(await screen.findByRole('alert')).toHaveTextContent('Database is down')
    fail = false
    await user.click(screen.getByRole('button', { name: 'Try again' }))
    expect(await screen.findByText('project_1')).toBeInTheDocument()
  })

  it('signs the user out and goes to Login when the token is rejected (401)', async () => {
    signIn()
    mockApi((req) => (req.path === '/projects' || req.path === '/auth/me' ? { status: 401, json: { detail: 'Invalid token' } } : undefined))
    renderApp('/dashboard')
    expect(await screen.findByRole('heading', { name: 'Log in' })).toBeInTheDocument()
    expect(localStorage.getItem('loomi.session')).toBeNull()
  })
})

describe('Create project', () => {
  it('creates a project and opens its page', async () => {
    signIn()
    const { calls } = mockApi(
      api((req) => {
        if (req.method === 'POST' && req.path === '/projects') return { json: { success: true, project_id: 'new1' } }
        if (req.method === 'GET' && req.path === '/projects/new1') {
          return { json: makeProject(9, { id: 'new1', project_name: 'Fraud demo', description: 'Quick test' }) }
        }
      }),
    )
    const user = userEvent.setup()
    renderApp('/dashboard')
    await screen.findByText('project_1')

    await user.click(screen.getByRole('button', { name: 'New project' }))
    const dialog = screen.getByRole('dialog', { name: 'New project' })
    await user.type(within(dialog).getByLabelText('Project name'), '  Fraud demo ')
    await user.type(within(dialog).getByLabelText('Description (optional)'), 'Quick test')
    await user.click(within(dialog).getByRole('button', { name: 'Create project' }))

    expect(await screen.findByRole('heading', { name: 'Fraud demo' })).toBeInTheDocument()
    const post = calls.find((c) => c.method === 'POST')
    expect(post.body).toEqual({ projectName: 'Fraud demo', description: 'Quick test' })
  })

  it('requires a name', async () => {
    signIn()
    const { calls } = mockApi(api())
    const user = userEvent.setup()
    renderApp('/dashboard')
    await screen.findByText('project_1')

    await user.click(screen.getByRole('button', { name: 'New project' }))
    const dialog = screen.getByRole('dialog', { name: 'New project' })
    await user.click(within(dialog).getByRole('button', { name: 'Create project' }))

    expect(within(dialog).getByText('Enter a project name.')).toBeInTheDocument()
    expect(calls.some((c) => c.method === 'POST')).toBe(false)
  })

  it('shows a duplicate name error on the name field and keeps the dialog open', async () => {
    signIn()
    mockApi(
      api((req) =>
        req.method === 'POST' ? { status: 400, json: { detail: 'Project with this name aleready exist.' } } : undefined,
      ),
    )
    const user = userEvent.setup()
    renderApp('/dashboard')
    await screen.findByText('project_1')

    await user.click(screen.getByRole('button', { name: 'New project' }))
    const dialog = screen.getByRole('dialog', { name: 'New project' })
    await user.type(within(dialog).getByLabelText('Project name'), 'project_1')
    await user.click(within(dialog).getByRole('button', { name: 'Create project' }))

    expect(await within(dialog).findByText('A project with this name already exists.')).toBeInTheDocument()
  })

  it('starts with an empty form every time it is opened', async () => {
    signIn()
    mockApi(api())
    const user = userEvent.setup()
    renderApp('/dashboard')
    await screen.findByText('project_1')

    await user.click(screen.getByRole('button', { name: 'New project' }))
    await user.type(screen.getByLabelText('Project name'), 'draft')
    await user.click(screen.getByRole('button', { name: 'Cancel' }))
    await user.click(screen.getByRole('button', { name: 'New project' }))
    expect(screen.getByLabelText('Project name')).toHaveValue('')
  })
})