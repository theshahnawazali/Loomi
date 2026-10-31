import { render } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { vi } from 'vitest'
import App from '../App'
import { AuthProvider } from '../context/AuthContext'

// A fake Supabase-style JWT. Only the payload matters to the app (it reads session_id).
export function fakeJwt(claims = { session_id: 'sess-123' }) {
  const b64 = (o) => btoa(JSON.stringify(o)).replace(/=+$/, '').replace(/\+/g, '-').replace(/\//g, '_')
  return `${b64({ alg: 'none' })}.${b64(claims)}.sig`
}

export const USER = {
  id: 'user-1',
  email: 'test@example.com',
  created_at: '2026-10-16T20:25:04Z',
  user_metadata: { display_name: 'Test User' },
}

// What POST /auth/login and /auth/signup return.
export const sessionResponse = () => ({
  user: USER,
  session: {
    access_token: fakeJwt(),
    refresh_token: 'refresh-abc',
    expires_at: 1792711593,
    user: USER,
  },
})

export function signIn() {
  localStorage.setItem(
    'loomi.session',
    JSON.stringify({
      accessToken: 'token-abc',
      refreshToken: 'refresh-abc',
      sessionId: 'sess-123',
      expiresAt: 1792711593,
      user: { id: USER.id, email: USER.email, name: 'Test User' },
    }),
  )
}

export const makeProject = (n, overrides = {}) => ({
  id: `p${n}`,
  user_id: USER.id,
  project_name: `project_${n}`,
  description: n % 2 ? `notes ${n}` : '',
  created_at: `2026-10-${String(10 + n).padStart(2, '0')}T10:00:00+00:00`,
  updated_at: null,
  ...overrides,
})

export function renderApp(route = '/') {
  return render(
    <MemoryRouter initialEntries={[route]} future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <AuthProvider>
        <App />
      </AuthProvider>
    </MemoryRouter>,
  )
}

// Replaces fetch. handler({ method, path, query, body, headers }) returns { status?, json? }.
// Returning nothing answers 404. `calls` records every request for assertions.
export function mockApi(handler) {
  const calls = []
  const fetchMock = vi.fn(async (input, init = {}) => {
    const url = new URL(String(input), 'http://localhost')
    const isForm = init.body instanceof FormData
    const req = {
      method: (init.method || 'GET').toUpperCase(),
      path: url.pathname.replace(/^\/api/, ''),
      query: url.searchParams,
      body: init.body && !isForm ? JSON.parse(init.body) : undefined,
      form: isForm ? init.body : undefined, // file uploads
      headers: init.headers ?? {},
    }
    calls.push(req)
    const res = (await handler(req)) ?? { status: 404, json: { detail: 'Not found' } }
    return new Response(JSON.stringify(res.json ?? {}), {
      status: res.status ?? 200,
      headers: { 'Content-Type': 'application/json' },
    })
  })
  vi.stubGlobal('fetch', fetchMock)
  return { calls, fetchMock }
}

// Default handler for the endpoints every signed-in page calls.
export const me = (req) =>
  req.method === 'GET' && req.path === '/auth/me' ? { json: { user: USER } } : undefined