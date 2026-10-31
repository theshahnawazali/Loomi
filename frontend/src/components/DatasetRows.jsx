import { useState } from 'react'
import { getFullDataset } from '../api/datasets'
import { useAuth } from '../context/AuthContext'
import { formatNumber } from '../lib/format'
import useSessionGuard from '../lib/useSessionGuard'
import DataTable from './DataTable'

// The first rows, with a button to load every row. `total` is the row count, when known.
export default function DatasetRows({ projectId, preview, total }) {
  const { token } = useAuth()
  const guard = useSessionGuard()
  const [full, setFull] = useState({ status: 'idle', rows: [], error: '' })
  const [showAll, setShowAll] = useState(false)

  const canShowMore = !(total && total <= preview.length)

  async function viewAll() {
    setShowAll(true)
    if (full.status === 'ready') return
    setFull({ status: 'loading', rows: [], error: '' })
    try {
      const rows = await getFullDataset(token, projectId)
      setFull({ status: 'ready', rows: Array.isArray(rows) ? rows : [], error: '' })
    } catch (err) {
      if (guard(err)) return
      setShowAll(false)
      setFull({ status: 'error', rows: [], error: err.message })
    }
  }

  const useFull = showAll && full.status === 'ready'

  return (
    <div className="subsection">
      <div className="subsection-head">
        <h3>{useFull ? 'All rows' : 'Preview'}</h3>
        {useFull ? (
          <button type="button" className="btn btn-ghost btn-sm" onClick={() => setShowAll(false)}>
            Show preview only
          </button>
        ) : (
          canShowMore && (
            <button type="button" className="btn btn-ghost btn-sm" onClick={viewAll} disabled={full.status === 'loading'}>
              {full.status === 'loading' ? 'Loading…' : total ? `View all ${formatNumber(total)} rows` : 'View all rows'}
            </button>
          )
        )}
      </div>

      {full.status === 'error' && (
        <div className="alert alert-error" role="alert">
          {full.error}
        </div>
      )}

      <DataTable
        key={useFull ? 'full' : 'preview'}
        rows={useFull ? full.rows : preview}
        label={useFull ? 'All rows' : 'Preview rows'}
      />
    </div>
  )
}