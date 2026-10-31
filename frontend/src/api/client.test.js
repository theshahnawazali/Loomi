import { describe, expect, it, vi } from 'vitest'
import { mockApi } from '../test/utils'
import { ApiError, request } from './client'

describe('request', () => {
  it('sends the Bearer token only when one is given', async () => {
    const { calls } = mockApi(() => ({ json: { ok: true } }))
    await request('/a', { token: 'abc' })
    await request('/b')
    expect(calls[0].headers.Authorization).toBe('Bearer abc')
    expect(calls[1].headers.Authorization).toBeUndefined()
  })

  it('sends the body as JSON', async () => {
    const { calls } = mockApi(() => ({ json: {} }))
    await request('/a', { method: 'POST', body: { x: 1 } })
    expect(calls[0].method).toBe('POST')
    expect(calls[0].body).toEqual({ x: 1 })
  })

  it('sends a FormData body untouched, without a JSON Content-Type', async () => {
    const { calls } = mockApi(() => ({ json: {} }))
    const form = new FormData()
    form.append('data', 'x.csv')
    await request('/upload', { method: 'POST', body: form, token: 't' })
    expect(calls[0].form.get('data')).toBe('x.csv')
    expect(calls[0].headers['Content-Type']).toBeUndefined()
    expect(calls[0].headers.Authorization).toBe('Bearer t')
  })

  it('explains a rate-limit response (429), whatever its body looks like', async () => {
    mockApi(() => ({ status: 429, json: { error: 'Rate limit exceeded: 5 per 1 minute' } }))
    const err = await request('/a').catch((e) => e)
    expect(err.status).toBe(429)
    expect(err.message).toMatch(/Too many requests/)
  })

  it('reads a plain {error: "..."} body', async () => {
    mockApi(() => ({ status: 400, json: { error: 'Bad thing' } }))
    await expect(request('/a')).rejects.toMatchObject({ message: 'Bad thing' })
  })

  it('returns parsed JSON on success', async () => {
    mockApi(() => ({ json: { hello: 'world' } }))
    await expect(request('/a')).resolves.toEqual({ hello: 'world' })
  })

  it('uses a plain-string FastAPI detail as the message', async () => {
    mockApi(() => ({ status: 400, json: { detail: 'Project with this name aleready exist.' } }))
    await expect(request('/a')).rejects.toMatchObject({
      name: 'ApiError',
      status: 400,
      message: 'Project with this name aleready exist.',
    })
  })

  it('turns FastAPI 422 validation errors into per-field messages', async () => {
    mockApi(() => ({
      status: 422,
      json: { detail: [{ loc: ['body', 'email'], msg: 'value is not a valid email address' }] },
    }))
    const err = await request('/a').catch((e) => e)
    expect(err).toBeInstanceOf(ApiError)
    expect(err.status).toBe(422)
    expect(err.fields).toEqual({ email: 'value is not a valid email address' })
  })

  it('reports the status when the error has no body', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response('', { status: 500 })))
    const err = await request('/a').catch((e) => e)
    expect(err.status).toBe(500)
    expect(err.message).toMatch(/HTTP 500/)
  })

  it('reports an unreachable server as status 0', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))
    const err = await request('/a').catch((e) => e)
    expect(err.status).toBe(0)
    expect(err.message).toMatch(/Can't reach the server/)
  })
})