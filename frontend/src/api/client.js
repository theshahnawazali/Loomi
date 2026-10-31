// Set VITE_API_BASE_URL in .env. Default "/api" goes through the Vite proxy (no CORS needed).
// A full URL like http://localhost:8000 calls the backend directly (backend must allow CORS).
const BASE = (import.meta.env.VITE_API_BASE_URL ?? '/api').replace(/\/+$/, '')

export class ApiError extends Error {
  constructor(message, status, fields = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.fields = fields
  }
}

// FastAPI sends either {detail: "text"} or, for validation errors (422),
// {detail: [{loc: [...], msg: "..."}]}. Normalise both into message + per-field errors.
function parseError(data) {
  const detail = data?.detail ?? data?.message ?? data?.error

  if (typeof detail === 'string') return { message: detail, fields: {} }

  if (Array.isArray(detail)) {
    const fields = {}
    for (const item of detail) {
      const key = Array.isArray(item.loc) ? item.loc[item.loc.length - 1] : null
      if (typeof key === 'string' && !fields[key]) fields[key] = item.msg
    }
    return { message: 'Please fix the highlighted fields.', fields }
  }

  return { message: 'Something went wrong. Please try again.', fields: {} }
}

export async function request(path, { method = 'GET', body, token } = {}) {
  // A FormData body (file upload) is sent as is; the browser adds the multipart Content-Type itself.
  const isForm = typeof FormData !== 'undefined' && body instanceof FormData

  let res
  try {
    res = await fetch(BASE + path, {
      method,
      headers: {
        ...(body && !isForm ? { 'Content-Type': 'application/json' } : {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: isForm ? body : body ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new ApiError("Can't reach the server. Check that the backend is running.", 0)
  }

  let data = null
  try {
    data = await res.json()
  } catch {
    // empty or non-JSON body
  }

  if (!res.ok) {
    // The backend allows only a few requests per minute on some endpoints.
    if (res.status === 429) throw new ApiError('Too many requests. Wait a minute and try again.', 429)

    const { message, fields } = parseError(data)
    // No error body (e.g. a proxy error): show the status so it can be debugged.
    const fallback = data ? message : `Request failed (HTTP ${res.status}). Check the backend URL and logs.`
    throw new ApiError(fallback, res.status, fields)
  }
  return data
}