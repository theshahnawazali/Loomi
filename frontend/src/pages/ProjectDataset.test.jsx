import { screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { makeProject, me, mockApi, renderApp, signIn } from '../test/utils'

// A tiny in-memory backend for one project.
function backend(initial = makeProject(1, { id: 'p1', project_name: 'Churn', description: 'Telecom data' })) {
  let project = { ...initial }
  return (req) => {
    if (me(req)) return me(req)
    if (req.path === '/projects' && req.method === 'GET') return { json: [project] }
    if (req.path !== `/projects/${project.id}` && !req.path.startsWith(`/projects/${project.id}/`)) {
      return { status: 404, json: { detail: 'Project not found' } }
    }
    if (req.method === 'GET') return { json: project }
    if (req.method === 'DELETE') return { json: { message: 'Project delete successfull.' } }
    if (req.method === 'PATCH' && req.path.endsWith('/name')) {
      project = { ...project, project_name: req.query.get('name'), updated_at: '2026-10-24T09:00:00+00:00' }
      return { json: { message: 'Name change successfull' } }
    }
    if (req.method === 'PATCH' && req.path.endsWith('/description')) {
      project = { ...project, description: req.query.get('description'), updated_at: '2026-10-24T09:00:00+00:00' }
      return { json: { message: 'ok' } }
    }
  }
}

describe('Project page', () => {
  it('shows the project details', async () => {
    signIn()
    mockApi(backend())
    renderApp('/projects/p1')
    expect(await screen.findByRole('heading', { name: 'Churn' })).toBeInTheDocument()
    expect(screen.getByText('Telecom data')).toBeInTheDocument()
    expect(screen.getByText('Not edited yet')).toBeInTheDocument()
  })

  it('says so when the project has no description', async () => {
    signIn()
    mockApi(backend(makeProject(2, { id: 'p1', project_name: 'Churn', description: '' })))
    renderApp('/projects/p1')
    expect(await screen.findByText('No description yet.')).toBeInTheDocument()
  })

  it('offers "Upload dataset" when the project has no dataset yet (preview answers 404)', async () => {
    signIn()
    mockApi(backend())
    renderApp('/projects/p1')
    const link = await screen.findByRole('link', { name: 'Upload dataset' })
    expect(link).toHaveAttribute('href', '/projects/p1/dataset')
    expect(screen.queryByRole('link', { name: 'Open dataset' })).not.toBeInTheDocument()
  })

  it('offers "Open dataset" when the project already has one', async () => {
    signIn()
    const base = backend()
    mockApi((req) => (req.path === '/datasets/p1/preview' ? { json: [{ a: 1 }] } : base(req)))
    renderApp('/projects/p1')
    const link = await screen.findByRole('link', { name: 'Open dataset' })
    expect(link).toHaveAttribute('href', '/projects/p1/dataset')
  })

  it('with a remembered dataset id, checks GET /datasets/{id} and offers "Open dataset"', async () => {
    signIn()
    localStorage.setItem('loomi.datasets', JSON.stringify({ p1: 'd1' }))
    const base = backend()
    const { calls } = mockApi((req) => (req.path === '/datasets/d1' ? { json: { id: 'd1', name: 'a.csv' } } : base(req)))
    renderApp('/projects/p1')
    expect(await screen.findByRole('link', { name: 'Open dataset' })).toBeInTheDocument()
    expect(calls.some((c) => c.path === '/datasets/p1/preview')).toBe(false)
  })

  it('offers "Upload dataset" and forgets the id when the backend says "No dataset found"', async () => {
    signIn()
    localStorage.setItem('loomi.datasets', JSON.stringify({ p1: 'gone' }))
    const base = backend()
    mockApi((req) =>
      req.path === '/datasets/gone' ? { status: 404, json: { detail: 'No dataset found with this dataset id.' } } : base(req),
    )
    renderApp('/projects/p1')
    expect(await screen.findByRole('link', { name: 'Upload dataset' })).toBeInTheDocument()
    expect(localStorage.getItem('loomi.datasets')).toBe('{}')
  })

  it('stays neutral when it cannot tell (rate limited), but still links to the dataset page', async () => {
    signIn()
    const base = backend()
    mockApi((req) => (req.path === '/datasets/p1/preview' ? { status: 429, json: { error: 'Rate limit exceeded' } } : base(req)))
    renderApp('/projects/p1')
    const link = await screen.findByRole('link', { name: 'Open dataset' })
    expect(link).toHaveAttribute('href', '/projects/p1/dataset')
  })

  it('shows "not found" for a project that does not exist', async () => {
    signIn()
    mockApi(backend())
    renderApp('/projects/unknown')
    expect(await screen.findByRole('heading', { name: 'Project not found' })).toBeInTheDocument()
  })

  it('shows "not found" for a malformed id (HTTP 422)', async () => {
    signIn()
    mockApi((req) => me(req) ?? { status: 422, json: { detail: [{ loc: ['path', 'project_id'], msg: 'bad uuid' }] } })
    renderApp('/projects/xyz')
    expect(await screen.findByRole('heading', { name: 'Project not found' })).toBeInTheDocument()
  })

  it('goes back to the project list', async () => {
    signIn()
    mockApi(backend())
    const user = userEvent.setup()
    renderApp('/projects/p1')
    await user.click(await screen.findByRole('link', { name: 'All projects' }))
    expect(await screen.findByRole('heading', { name: /Hi, Test/ })).toBeInTheDocument()
  })
})

describe('Edit project', () => {
  it('updates both name and description with one PATCH each, then refreshes the page', async () => {
    signIn()
    const { calls } = mockApi(backend())
    const user = userEvent.setup()
    renderApp('/projects/p1')
    await user.click(await screen.findByRole('button', { name: 'Edit' }))

    const dialog = screen.getByRole('dialog', { name: 'Edit project' })
    const name = within(dialog).getByLabelText('Project name')
    const description = within(dialog).getByLabelText('Description')
    expect(name).toHaveValue('Churn')
    await user.clear(name)
    await user.type(name, 'Churn v2')
    await user.clear(description)
    await user.type(description, 'Updated & better')
    await user.click(within(dialog).getByRole('button', { name: 'Save changes' }))

    expect(await screen.findByRole('heading', { name: 'Churn v2' })).toBeInTheDocument()
    expect(screen.getByText('Updated & better')).toBeInTheDocument()
    expect(screen.queryByText('Not edited yet')).not.toBeInTheDocument()

    const patches = calls.filter((c) => c.method === 'PATCH')
    expect(patches.map((p) => p.path)).toEqual(['/projects/p1/name', '/projects/p1/description'])
    expect(patches[0].query.get('name')).toBe('Churn v2')
    expect(patches[1].query.get('description')).toBe('Updated & better')
  })

  it('only calls the endpoint for the field that changed', async () => {
    signIn()
    const { calls } = mockApi(backend())
    const user = userEvent.setup()
    renderApp('/projects/p1')
    await user.click(await screen.findByRole('button', { name: 'Edit' }))

    const dialog = screen.getByRole('dialog', { name: 'Edit project' })
    const description = within(dialog).getByLabelText('Description')
    await user.clear(description)
    await user.type(description, 'Only this')
    await user.click(within(dialog).getByRole('button', { name: 'Save changes' }))

    await screen.findByText('Only this')
    expect(calls.filter((c) => c.method === 'PATCH').map((p) => p.path)).toEqual(['/projects/p1/description'])
  })

  it('keeps Save disabled until something changes', async () => {
    signIn()
    mockApi(backend())
    const user = userEvent.setup()
    renderApp('/projects/p1')
    await user.click(await screen.findByRole('button', { name: 'Edit' }))

    const dialog = screen.getByRole('dialog', { name: 'Edit project' })
    const save = within(dialog).getByRole('button', { name: 'Save changes' })
    expect(save).toBeDisabled()
    await user.type(within(dialog).getByLabelText('Project name'), '!')
    expect(save).toBeEnabled()
  })

  it('shows a duplicate-name error on the field', async () => {
    signIn()
    const base = backend()
    mockApi((req) =>
      req.method === 'PATCH' ? { status: 400, json: { detail: 'Project with this name aleready exist.' } } : base(req),
    )
    const user = userEvent.setup()
    renderApp('/projects/p1')
    await user.click(await screen.findByRole('button', { name: 'Edit' }))

    const dialog = screen.getByRole('dialog', { name: 'Edit project' })
    const name = within(dialog).getByLabelText('Project name')
    await user.clear(name)
    await user.type(name, 'Taken')
    await user.click(within(dialog).getByRole('button', { name: 'Save changes' }))

    expect(await within(dialog).findByText('A project with this name already exists.')).toBeInTheDocument()
  })
})

describe('Delete project', () => {
  it('asks for confirmation, deletes, and returns to the list with a notice', async () => {
    signIn()
    const { calls } = mockApi(backend())
    const user = userEvent.setup()
    renderApp('/projects/p1')
    await user.click(await screen.findByRole('button', { name: 'Delete' }))

    const dialog = screen.getByRole('dialog', { name: 'Delete this project?' })
    expect(within(dialog).getByText('Churn')).toBeInTheDocument()
    expect(calls.some((c) => c.method === 'DELETE')).toBe(false) // nothing deleted yet

    await user.click(within(dialog).getByRole('button', { name: 'Delete project' }))

    expect(await screen.findByRole('status')).toHaveTextContent('Deleted “Churn”.')
    expect(calls.find((c) => c.method === 'DELETE').path).toBe('/projects/p1')
  })

  it('does nothing when the user cancels', async () => {
    signIn()
    const { calls } = mockApi(backend())
    const user = userEvent.setup()
    renderApp('/projects/p1')
    await user.click(await screen.findByRole('button', { name: 'Delete' }))
    await user.click(within(screen.getByRole('dialog', { name: 'Delete this project?' })).getByRole('button', { name: 'Cancel' }))

    await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Delete this project?' })).not.toBeInTheDocument())
    expect(calls.some((c) => c.method === 'DELETE')).toBe(false)
    expect(screen.getByRole('heading', { name: 'Churn' })).toBeInTheDocument()
  })

  it('shows the error and stays on the page when delete fails', async () => {
    signIn()
    const base = backend()
    mockApi((req) => (req.method === 'DELETE' ? { status: 500, json: { detail: 'Could not delete' } } : base(req)))
    const user = userEvent.setup()
    renderApp('/projects/p1')
    await user.click(await screen.findByRole('button', { name: 'Delete' }))

    const dialog = screen.getByRole('dialog', { name: 'Delete this project?' })
    await user.click(within(dialog).getByRole('button', { name: 'Delete project' }))

    expect(await within(dialog).findByRole('alert')).toHaveTextContent('Could not delete')
    expect(within(dialog).getByRole('button', { name: 'Delete project' })).toBeEnabled()
  })
})