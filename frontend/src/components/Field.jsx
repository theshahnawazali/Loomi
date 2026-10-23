import { useId, useState } from 'react'

export default function Field({ label, error, hint, type = 'text', multiline = false, ...inputProps }) {
  const id = useId()
  const [shown, setShown] = useState(false)
  const isPassword = type === 'password'

  const shared = {
    id,
    'aria-invalid': Boolean(error),
    'aria-describedby': error ? `${id}-err` : hint ? `${id}-hint` : undefined,
    ...inputProps,
  }

  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <div className="input-wrap">
        {multiline ? (
          <textarea className={`input textarea${error ? ' invalid' : ''}`} rows={4} {...shared} />
        ) : (
          <input
            className={`input${error ? ' invalid' : ''}${isPassword ? ' has-toggle' : ''}`}
            type={isPassword && shown ? 'text' : type}
            {...shared}
          />
        )}
        {isPassword && (
          <button
            type="button"
            className="pw-toggle"
            onClick={() => setShown((s) => !s)}
            aria-pressed={shown}
          >
            {shown ? 'Hide' : 'Show'}
          </button>
        )}
      </div>
      {error ? (
        <p className="field-error" id={`${id}-err`}>
          {error}
        </p>
      ) : hint ? (
        <p className="hint" id={`${id}-hint`}>
          {hint}
        </p>
      ) : null}
    </div>
  )
}