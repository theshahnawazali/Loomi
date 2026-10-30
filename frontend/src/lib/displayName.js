export function firstName(user) {
  if (user?.name) return user.name.trim().split(/\s+/)[0]
  if (user?.email) return user.email.split('@')[0]
  return 'there'
}