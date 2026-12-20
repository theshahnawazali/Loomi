import { createContext, useCallback, useContext, useMemo, useState } from 'react'

const STORAGE_KEY = 'loomi.session'
const AuthContext = createContext(null)

function readSession() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    const parsed = raw ? JSON.parse(raw) : null
    return parsed?.accessToken ? parsed : null
  } catch {
    return null
  }
}

export function AuthProvider({ children }) {
  const [session, setSession] = useState(readSession)

  // session = { accessToken, refreshToken, sessionId, expiresAt, user }
  const signIn = useCallback((next) => {
    setSession(next)
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next))
    } catch {
      // storage blocked; session lasts until reload
    }
  }, [])

  // Replace only the user part of the stored session (e.g. after GET /auth/me).
  const updateUser = useCallback((user) => {
    setSession((prev) => {
      if (!prev) return prev
      const next = { ...prev, user }
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(next))
      } catch {
        // ignore
      }
      return next
    })
  }, [])

  const signOut = useCallback(() => {
    setSession(null)
    try {
      localStorage.removeItem(STORAGE_KEY)
    } catch {
      // ignore
    }
  }, [])

  const value = useMemo(
    () => ({
      token: session?.accessToken ?? null,
      refreshToken: session?.refreshToken ?? null,
      sessionId: session?.sessionId ?? null,
      expiresAt: session?.expiresAt ?? null,
      user: session?.user ?? null,
      isAuthenticated: Boolean(session?.accessToken),
      signIn,
      signOut,
      updateUser,
    }),
    [session, signIn, signOut, updateUser],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside <AuthProvider>')
  return ctx
}