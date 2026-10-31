import { describe, expect, it } from 'vitest'
import { makeProject, mockApi } from '../test/utils'
import {
  createProject,
  deleteProject,
  parseProject,
  renameProject,
  setProjectDescription,
} from './projects'

describe('project API calls', () => {
  it('creates a project with only the name when there is no description', async () => {
    const { calls } = mockApi(() => ({ json: { success: true, project_id: 'p1' } }))
    await createProject('tok', { name: 'Churn', description: '' })
    expect(calls[0]).toMatchObject({ method: 'POST', path: '/projects', body: { projectName: 'Churn' } })
    expect(calls[0].body).not.toHaveProperty('description')
    expect(calls[0].headers.Authorization).toBe('Bearer tok')
  })

  it('includes the description when given', async () => {
    const { calls } = mockApi(() => ({ json: {} }))
    await createProject('tok', { name: 'Churn', description: 'Telecom data' })
    expect(calls[0].body).toEqual({ projectName: 'Churn', description: 'Telecom data' })
  })

  it('sends rename as query params, encoded', async () => {
    const { calls } = mockApi(() => ({ json: {} }))
    await renameProject('tok', 'p1', 'a & b? #1')
    expect(calls[0].method).toBe('PATCH')
    expect(calls[0].path).toBe('/projects/p1/name')
    expect(calls[0].query.get('project_id')).toBe('p1')
    expect(calls[0].query.get('name')).toBe('a & b? #1')
    expect(calls[0].body).toBeUndefined()
  })

  it('sends description as query params, encoded', async () => {
    const { calls } = mockApi(() => ({ json: {} }))
    await setProjectDescription('tok', 'p1', 'line one & two')
    expect(calls[0].path).toBe('/projects/p1/description')
    expect(calls[0].query.get('description')).toBe('line one & two')
  })

  it('deletes with the DELETE method', async () => {
    const { calls } = mockApi(() => ({ json: {} }))
    await deleteProject('tok', 'p1')
    expect(calls[0]).toMatchObject({ method: 'DELETE', path: '/projects/p1' })
  })
})

describe('parseProject', () => {
  it('maps snake_case API fields to the UI shape', () => {
    expect(parseProject(makeProject(1))).toEqual({
      id: 'p1',
      name: 'project_1',
      description: 'notes 1',
      createdAt: '2026-10-11T10:00:00+00:00',
      updatedAt: null,
      datasetId: null,
    })
  })

  it('picks up the dataset id if the backend ever sends it', () => {
    expect(parseProject({ id: 'x', dataset_id: 'd1' }).datasetId).toBe('d1')
    expect(parseProject({ id: 'x', dataset: { id: 'd2' } }).datasetId).toBe('d2')
  })

  it('turns a null description into an empty string', () => {
    expect(parseProject({ id: 'x', project_name: 'n', description: null }).description).toBe('')
  })
})