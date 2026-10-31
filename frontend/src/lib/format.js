export function formatDate(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return ''
  return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

export function formatNumber(n) {
  return Number.isFinite(n) ? n.toLocaleString('en-IN') : ''
}

// Takes megabytes. Returns '' when unknown (the info endpoint rounds small files down to 0).
export function formatSize(mb) {
  if (!Number.isFinite(mb) || mb <= 0) return ''
  if (mb < 1) return `${Math.max(1, Math.round(mb * 1024))} KB`
  return `${mb.toFixed(1)} MB`
}

export function formatDateTime(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return ''
  return d.toLocaleString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  })
}