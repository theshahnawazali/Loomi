import { request } from './client'

const enc = encodeURIComponent

/* ---------- Short-lived GET cache ----------
   The backend allows only 5 requests per minute on each dataset endpoint, and React's dev
   mode runs effects twice. Identical GETs share one request for 20 seconds. A failed request
   is never kept, and any change (upload, target, delete) clears everything. */
const TTL_MS = 20_000
const cache = new Map()

function cachedGet(path, token, { fresh = false } = {}) {
  const hit = cache.get(path)
  if (!fresh && hit && Date.now() - hit.at < TTL_MS) return hit.promise

  const promise = request(path, { token })
  cache.set(path, { at: Date.now(), promise })
  promise.catch(() => {
    if (cache.get(path)?.promise === promise) cache.delete(path)
  })
  return promise
}

export const clearDatasetCache = () => cache.clear()

/* ---------- Endpoints (all need the Bearer token) ---------- */

export const getDatasetInfo = (token, datasetId) => cachedGet(`/datasets/${enc(datasetId)}`, token)

// First rows only (10). Note: this one and the full dataset take the PROJECT id.
export const getPreview = (token, projectId) => cachedGet(`/datasets/${enc(projectId)}/preview`, token)

export const getFullDataset = (token, projectId) => cachedGet(`/project/${enc(projectId)}/datasets`, token)

export const getColumns = (token, datasetId, options) =>
  cachedGet(`/datasets/${enc(datasetId)}/columns`, token, options)

// multipart/form-data: a `data` text field and the `file`.
export async function uploadDataset(token, projectId, file) {
  const form = new FormData()
  form.append('data', file.name) // what the backend's `data` form field expects (see api notes in README)
  form.append('file', file)
  try {
    return await request(`/projects/${enc(projectId)}/datasets`, { method: 'POST', token, body: form })
  } finally {
    clearDatasetCache()
  }
}

export async function setTargetColumn(token, datasetId, column) {
  try {
    return await request(`/datasets/${enc(datasetId)}/target`, {
      method: 'POST',
      token,
      body: { target_column: column }, // field name of the backend's TargetColumn model
    })
  } finally {
    clearDatasetCache()
  }
}

export async function deleteDataset(token, datasetId) {
  try {
    return await request(`/datasets/${enc(datasetId)}`, { method: 'DELETE', token })
  } finally {
    clearDatasetCache()
  }
}

/* ---------- API shape -> UI shape ---------- */

export const parseUpload = (r = {}) => ({
  id: r.dataset_id,
  name: r.filename ?? '',
  rows: r.row_count ?? null,
  columns: r.column_count ?? null,
  sizeMb: r.file_size_mb ?? null,
})

export const parseDatasetInfo = (d = {}) => ({
  id: d.id,
  name: d.name ?? '',
  rows: d.rows ?? null,
  columns: d.columns ?? null,
  sizeMb: d.size ?? null,
})

export const parseColumn = (c = {}) => ({
  id: c.id,
  name: c.column_name ?? '',
  type: c.dtypes ?? '',
  missing: c.missing_count ?? c.null_count ?? 0,
  unique: c.unique_count ?? null,
})

/* ---------- Remembering which dataset belongs to which project ----------
   Only the upload response contains the dataset id, and GET /projects/{id} does not return it.
   Until the backend does, keep it in this browser. */
const REGISTRY_KEY = 'loomi.datasets'

function readRegistry() {
  try {
    return JSON.parse(localStorage.getItem(REGISTRY_KEY)) ?? {}
  } catch {
    return {}
  }
}

function writeRegistry(map) {
  try {
    localStorage.setItem(REGISTRY_KEY, JSON.stringify(map))
  } catch {
    // storage blocked; the id is simply not remembered
  }
}

export const rememberDatasetId = (projectId, datasetId) =>
  writeRegistry({ ...readRegistry(), [projectId]: datasetId })

export const recallDatasetId = (projectId) => readRegistry()[projectId] ?? null

export function forgetDatasetId(projectId) {
  const { [projectId]: _removed, ...rest } = readRegistry()
  writeRegistry(rest)
}