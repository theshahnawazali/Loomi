import { useState } from 'react'
import { formatNumber } from '../lib/format'

function Cell({ value }) {
  if (value === null || value === undefined || value === '') {
    return (
      <td>
        <span className="null" aria-label="empty">
          –
        </span>
      </td>
    )
  }
  const text = String(value)
  return (
    <td className={typeof value === 'number' ? 'num' : undefined} title={text.length > 30 ? text : undefined}>
      {text}
    </td>
  )
}

// rows: array of plain objects. Column names come from the first row.
export default function DataTable({ rows, pageSize = 50, label }) {
  const [page, setPage] = useState(0)

  if (!rows.length) return <p className="state-text">No rows to show.</p>

  const columns = Object.keys(rows[0])
  const pages = Math.ceil(rows.length / pageSize)
  const start = page * pageSize
  const visible = rows.slice(start, start + pageSize)

  return (
    <>
      <div className="table-wrap" tabIndex={0} role="region" aria-label={label}>
        <table className="data-table">
          <thead>
            <tr>
              {columns.map((c) => (
                <th key={c} scope="col">
                  {c}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {visible.map((row, i) => (
              <tr key={start + i}>
                {columns.map((c) => (
                  <Cell key={c} value={row[c]} />
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {pages > 1 && (
        <div className="pager">
          <span>
            Rows {formatNumber(start + 1)}–{formatNumber(start + visible.length)} of {formatNumber(rows.length)}
          </span>
          <span className="pager-actions">
            <button type="button" className="btn btn-ghost btn-sm" disabled={page === 0} onClick={() => setPage(page - 1)}>
              Previous
            </button>
            <button
              type="button"
              className="btn btn-ghost btn-sm"
              disabled={page >= pages - 1}
              onClick={() => setPage(page + 1)}
            >
              Next
            </button>
          </span>
        </div>
      )}
    </>
  )
}