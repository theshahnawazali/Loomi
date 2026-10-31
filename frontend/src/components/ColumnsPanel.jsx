import { useCallback, useEffect, useState } from 'react'
import { getColumns, parseColumn, setTargetColumn } from '../api/datasets'
import { useAuth } from '../context/AuthContext'
import { formatNumber } from '../lib/format'
import useSessionGuard from '../lib/useSessionGuard'

// Column details, plus choosing the column the model should predict (the target).
export default function ColumnsPanel({ datasetId }) {
  const { token } = useAuth()
  const guard = useSessionGuard()

  const [state, setState] = useState({ status: 'loading', columns: [], error: '' })
  const [choice, setChoice] = useState('')
  const [target, setTarget] = useState('') // the target saved during this visit
  const [saving, setSaving] = useState(false)
  const [saveError, setSaveError] = useState('')

  const load = useCallback(
    async ({ fresh = false } = {}) => {
      setState((s) => ({ ...s, status: 'loading' }))
      try {
        const data = await getColumns(token, datasetId, { fresh })
        const columns = (Array.isArray(data) ? data : []).map(parseColumn)
        setState({ status: 'ready', columns, error: '' })
      } catch (err) {
        if (guard(err)) return
        setState({ status: 'error', columns: [], error: err.message })
      }
    },
    [token, datasetId, guard],
  )

  useEffect(() => {
    load()
  }, [load])

  async function saveTarget() {
    setSaveError('')
    setSaving(true)
    try {
      await setTargetColumn(token, datasetId, choice)
      setTarget(choice)
    } catch (err) {
      if (guard(err)) return
      setSaveError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const { status, columns, error } = state

  return (
    <section className="subsection" aria-labelledby="columns-title">
      <h3 id="columns-title">Columns</h3>

      {status === 'loading' && (
        <p className="state-text" role="status">
          Loading columns…
        </p>
      )}

      {status === 'error' && (
        <div className="alert alert-error" role="alert">
          <p>{error}</p>
          <button type="button" className="btn btn-ghost btn-sm" onClick={() => load()}>
            Try again
          </button>
        </div>
      )}

      {status === 'ready' && columns.length === 0 && (
        <div className="alert alert-info" role="status">
          <p>Your columns are still being analysed. This usually takes a few seconds.</p>
          <button type="button" className="btn btn-ghost btn-sm" onClick={() => load({ fresh: true })}>
            Check again
          </button>
        </div>
      )}

      {status === 'ready' && columns.length > 0 && (
        <>
          <p className="section-sub">Pick the column you want the model to predict.</p>

          <div className="table-wrap tall" tabIndex={0} role="region" aria-label="Dataset columns">
            <table className="data-table columns-table">
              <thead>
                <tr>
                  <th scope="col">Predict</th>
                  <th scope="col">Column</th>
                  <th scope="col">Type</th>
                  <th scope="col" className="num">
                    Missing
                  </th>
                  <th scope="col" className="num">
                    Unique values
                  </th>
                </tr>
              </thead>
              <tbody>
                {columns.map((c) => (
                  <tr key={c.id ?? c.name} className={c.name === target ? 'is-target' : undefined}>
                    <td>
                      <input
                        type="radio"
                        name="target"
                        value={c.name}
                        checked={choice === c.name}
                        onChange={() => setChoice(c.name)}
                        aria-label={`Predict ${c.name}`}
                      />
                    </td>
                    <td className="col-name">
                      {c.name}
                      {c.name === target && <span className="tag tag-accent">Target</span>}
                    </td>
                    <td className="muted">{c.type}</td>
                    <td className={`num${c.missing > 0 ? ' warn' : ''}`}>{formatNumber(c.missing)}</td>
                    <td className="num">{formatNumber(c.unique)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {saveError && (
            <div className="alert alert-error" role="alert">
              {saveError}
            </div>
          )}
          {target && !saveError && (
            <div className="alert alert-ok" role="status">
              Target column set to {target}.
            </div>
          )}

          <div className="subsection-actions">
            <button
              type="button"
              className="btn btn-primary"
              onClick={saveTarget}
              disabled={!choice || choice === target || saving}
            >
              {saving ? 'Saving…' : 'Set as target'}
            </button>
          </div>
        </>
      )}
    </section>
  )
}