import { request } from './client'

// Change these two paths if your FastAPI router uses a different prefix.
export const ENDPOINTS = {
  signup: '/auth/signup',
  login: '/auth/login',
  me: '/auth/me',
}

export const signup = ({ name, email, password }) =>
  request(ENDPOINTS.signup, { method: 'POST', body: { name, email, password } })

export const login = ({ email, password }) =>
  request(ENDPOINTS.login, { method: 'POST', body: { email, password } })

// Current user. The Bearer token is required.
export const getMe = (token) => request(ENDPOINTS.me, { token })

// Update name and/or email. Send only the fields that changed: { name?, email? }.
// Expects the updated Supabase user back as { user: {...} }.
export const updateMe = (token, changes) =>
  request(ENDPOINTS.me, { method: 'PATCH', token, body: changes })

// { id, email, user_metadata: { display_name } }  ->  { id, email, name }
export function parseUser(u = {}) {
  return {
    id: u.id ?? null,
    email: u.email ?? null,
    name: u.user_metadata?.display_name ?? null,
    createdAt: u.created_at ?? null,
    // Set by Supabase while an email change is waiting for confirmation.
    pendingEmail: u.new_email ?? null,
  }
}

// The session id is not a separate field in the response; it is the `session_id` claim inside the access token.
function readJwtClaims(token) {
  try {
    const payload = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    return JSON.parse(atob(payload))
  } catch {
    return {}
  }
}

// Turns the Supabase-style response ({ user, session: { access_token, refresh_token, ... } })
// into the shape the app stores. Returns null when there is no session (e.g. email confirmation pending).
export function parseSession(data) {
  const s = data?.session
  if (!s?.access_token) return null

  const u = s.user ?? data.user ?? {}
  return {
    accessToken: s.access_token,
    refreshToken: s.refresh_token ?? null,
    sessionId: readJwtClaims(s.access_token).session_id ?? null,
    expiresAt: s.expires_at ?? null,
    user: parseUser(u),
  }
}