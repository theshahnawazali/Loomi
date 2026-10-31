import { describe, expect, it } from 'vitest'
import { mockApi } from '../test/utils'
import {
  deleteDataset,
  forgetDatasetId,
  getColumns,
  getPreview,
  parseColumn,
  parseDatasetInfo,
  parseUpload,
  recallDatasetId,
  rememberDatasetId,
  setTargetColumn,
  uploadDataset,
} from './datasets'

describe('GET cache', () => {
  it('shares one request between identical GETs (React dev mode runs effects twice)', async () => {
    const { calls } = mockApi(() => ({ json: [{ a: 1 }] }))
    const [a, b] = await Promise.all([getPreview('t', 'p1'), getPreview('t', 'p1')])
    expect(a).toEqual(b)
    expect(calls).toHaveLength(1)
  })

  it('keeps different URLs apart', async () => {
    const { calls } = mockApi(() => ({ json: [] }))
    await getPreview('t', 'p1')
    await getPreview('t', 'p2')
    expect(calls.map((c) => c.path)).toEqual(['/datasets/p1/preview', '/datasets/p2/preview'])
  })

  it('does not remember a failed request', async () => {
    let fail = true
    const { calls } = mockApi(() => (fail ? { status: 500, json: { detail: 'down' } } : { json: [] }))
    await expect(getColumns('t', 'd1')).rejects.toMatchObject({ status: 500 })
    fail = false
    await expect(getColumns('t', 'd1')).resolves.toEqual([])
    expect(calls).toHaveLength(2)
  })

  it('skips the cache when asked for a fresh copy', async () => {
    const { calls } = mockApi(() => ({ json: [] }))
    await getColumns('t', 'd1')
    await getColumns('t', 'd1', { fresh: true })
    expect(calls).toHaveLength(2)
  })

  it('is cleared by changes, so the next read is real', async () => {
    const { calls } = mockApi(() => ({ json: {} }))
    await getColumns('t', 'd1')
    await setTargetColumn('t', 'd1', 'Survived')
    await getColumns('t', 'd1')
    expect(calls.filter((c) => c.method === 'GET')).toHaveLength(2)
  })
})

describe('writes', () => {
  it('uploads multipart with the file name in `data` and the file in `file`', async () => {
    const { calls } = mockApi(() => ({ json: { dataset_id: 'd1' } }))
    const file = new File(['a,b\n1,2'], 'titanic.csv', { type: 'text/csv' })
    await uploadDataset('tok', 'p1', file)
    expect(calls[0]).toMatchObject({ method: 'POST', path: '/projects/p1/datasets' })
    expect(calls[0].form.get('data')).toBe('titanic.csv')
    expect(calls[0].form.get('file').name).toBe('titanic.csv')
    expect(calls[0].headers.Authorization).toBe('Bearer tok')
  })

  it('sets the target column', async () => {
    const { calls } = mockApi(() => ({ json: {} }))
    await setTargetColumn('t', 'd1', 'Survived')
    expect(calls[0]).toMatchObject({ method: 'POST', path: '/datasets/d1/target', body: { target_column: 'Survived' } })
  })

  it('deletes a dataset', async () => {
    const { calls } = mockApi(() => ({ json: {} }))
    await deleteDataset('t', 'd1')
    expect(calls[0]).toMatchObject({ method: 'DELETE', path: '/datasets/d1' })
  })
})

describe('parsers', () => {
  it('parseUpload', () => {
    expect(parseUpload({ dataset_id: 'd1', filename: 'a.csv', row_count: 891, column_count: 12, file_size_mb: 0.05 })).toEqual({
      id: 'd1',
      name: 'a.csv',
      rows: 891,
      columns: 12,
      sizeMb: 0.05,
    })
  })

  it('parseDatasetInfo', () => {
    expect(parseDatasetInfo({ id: 'd1', name: 'a.csv', rows: 3, columns: 2, size: 0 })).toEqual({
      id: 'd1',
      name: 'a.csv',
      rows: 3,
      columns: 2,
      sizeMb: 0,
    })
  })

  it('parseColumn maps the backend names', () => {
    expect(parseColumn({ id: 'c1', column_name: 'Age', dtypes: 'float64', missing_count: 177, unique_count: 88 })).toEqual({
      id: 'c1',
      name: 'Age',
      type: 'float64',
      missing: 177,
      unique: 88,
    })
  })

  it('parseColumn falls back to null_count when missing_count is absent', () => {
    expect(parseColumn({ column_name: 'x', null_count: 4 }).missing).toBe(4)
  })
})

describe('remembered dataset ids', () => {
  it('remembers one id per project and forgets it on request', () => {
    expect(recallDatasetId('p1')).toBeNull()
    rememberDatasetId('p1', 'd1')
    rememberDatasetId('p2', 'd2')
    expect(recallDatasetId('p1')).toBe('d1')
    forgetDatasetId('p1')
    expect(recallDatasetId('p1')).toBeNull()
    expect(recallDatasetId('p2')).toBe('d2')
  })

  it('survives corrupted storage', () => {
    localStorage.setItem('loomi.datasets', '{not json')
    expect(recallDatasetId('p1')).toBeNull()
    expect(() => rememberDatasetId('p1', 'd1')).not.toThrow()
    expect(recallDatasetId('p1')).toBe('d1')
  })
})