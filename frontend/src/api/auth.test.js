import { describe, expect, it } from 'vitest'
import { fakeJwt, sessionResponse } from '../test/utils'
import { parseSession, parseUser } from './auth'

describe('parseSession', () => {
  it('returns null when the response has no session (e.g. email confirmation pending)', () => {
    expect(parseSession({ user: { id: '1' }, session: null })).toBeNull()
    expect(parseSession(undefined)).toBeNull()
  })

  it('extracts tokens, expiry and user from a Supabase-style response', () => {
    const session = parseSession(sessionResponse())
    expect(session).toMatchObject({
      refreshToken: 'refresh-abc',
      expiresAt: 1792711593,
      user: { id: 'user-1', email: 'test@example.com', name: 'Test User' },
    })
    expect(session.accessToken).toContain('.')
  })

  it('reads the session id from the access token claims', () => {
    expect(parseSession(sessionResponse()).sessionId).toBe('sess-123')
  })

  it('handles base64url characters in the token payload', () => {
    const data = sessionResponse()
    data.session.access_token = fakeJwt({ session_id: 'a?b>c', note: '???>>>' })
    expect(parseSession(data).sessionId).toBe('a?b>c')
  })

  it('sets sessionId to null when the token is not a JWT', () => {
    const data = sessionResponse()
    data.session.access_token = 'not-a-jwt'
    expect(parseSession(data).sessionId).toBeNull()
  })
})

describe('parseUser', () => {
  it('maps the Supabase user to the shape the UI uses', () => {
    expect(
      parseUser({
        id: 'u1',
        email: 'a@b.com',
        created_at: '2026-10-16T20:25:04Z',
        new_email: 'new@b.com',
        user_metadata: { display_name: 'Ada' },
      }),
    ).toEqual({
      id: 'u1',
      email: 'a@b.com',
      name: 'Ada',
      createdAt: '2026-10-16T20:25:04Z',
      pendingEmail: 'new@b.com',
    })
  })

  it('does not crash on an empty user', () => {
    expect(parseUser()).toMatchObject({ id: null, email: null, name: null, pendingEmail: null })
  })
})