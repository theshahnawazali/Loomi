import { describe, expect, it } from 'vitest'
import { validateEmail, validateName, validatePassword, validateProjectName } from './validate'

describe('validateName', () => {
  it('rejects empty and whitespace-only names', () => {
    expect(validateName('')).toBeTruthy()
    expect(validateName('   ')).toBeTruthy()
  })
  it('rejects a single character', () => {
    expect(validateName('A')).toMatch(/at least 2/)
  })
  it('accepts a normal name', () => {
    expect(validateName('Shahnawaz Ali')).toBe('')
  })
})

describe('validateEmail', () => {
  it.each(['', 'plain', 'a@b', 'a b@c.com', '@c.com'])('rejects %j', (value) => {
    expect(validateEmail(value)).toBeTruthy()
  })
  it('accepts a valid address and trims spaces', () => {
    expect(validateEmail('  name@example.com ')).toBe('')
  })
})

describe('validatePassword', () => {
  it('requires a value', () => {
    expect(validatePassword('')).toBeTruthy()
  })
  it('only enforces length in strict mode (signup)', () => {
    expect(validatePassword('short')).toBe('')
    expect(validatePassword('short', { strict: true })).toMatch(/8 characters/)
    expect(validatePassword('longenough', { strict: true })).toBe('')
  })
})

describe('validateProjectName', () => {
  it('requires a non-blank name', () => {
    expect(validateProjectName('')).toBeTruthy()
    expect(validateProjectName('  ')).toBeTruthy()
    expect(validateProjectName('My project')).toBe('')
  })
})