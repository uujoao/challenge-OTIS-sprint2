import { useState } from 'react'
import { ErrorBox } from './Feedback.jsx'

export function Field({ label, wide = false, children }) {
  return (
    <label className={wide ? 'field field-wide' : 'field'}>
      <span>{label}</span>
      {children}
    </label>
  )
}

export function Select({ options, placeholder = 'Selecione', ...props }) {
  return (
    <select {...props}>
      <option value="">{placeholder}</option>
      {options.map((option) => (
        <option key={option} value={option}>{option}</option>
      ))}
    </select>
  )
}

/**
 * Formulário com controle de envio e exibição de erros.
 * `onSubmit` recebe um objeto com os campos (pelo atributo name).
 */
export function Form({ onSubmit, onCancel, submitLabel, children }) {
  const [sending, setSending] = useState(false)
  const [error, setError] = useState(null)

  async function handleSubmit(event) {
    event.preventDefault()
    const values = Object.fromEntries(new FormData(event.currentTarget))
    setSending(true)
    setError(null)
    try {
      await onSubmit(values)
    } catch (failure) {
      setError(failure.message)
    } finally {
      setSending(false)
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <div className="form-grid">{children}</div>
      {error && <ErrorBox message={error} />}
      <div className="form-actions">
        <button type="button" className="button button-ghost" onClick={onCancel}>Cancelar</button>
        <button type="submit" className="button button-primary" disabled={sending}>
          {sending ? 'Enviando...' : submitLabel}
        </button>
      </div>
    </form>
  )
}
