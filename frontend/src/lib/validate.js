const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/

export const validateName = (v) => {
  const s = v.trim()
  if (!s) return 'Enter your name.'
  if (s.length < 2) return 'Name must be at least 2 characters.'
  return ''
}

export const validateEmail = (v) => {
  const s = v.trim()
  if (!s) return 'Enter your email.'
  if (!EMAIL_RE.test(s)) return 'Enter a valid email address, like name@example.com.'
  return ''
}

export const validatePassword = (v, { strict = false } = {}) => {
  if (!v) return 'Enter your password.'
  if (strict && v.length < 8) return 'Use at least 8 characters.'
  return ''
}

export const validateProjectName = (v) => {
  if (!v.trim()) return 'Enter a project name.'
  return ''
}