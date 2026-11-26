import { LoaderCircle, TriangleAlert } from 'lucide-react'

export function Loading() {
  return (
    <div className="state" role="status">
      <LoaderCircle className="spin" aria-hidden="true" />
      Carregando dados...
    </div>
  )
}

export function ErrorBox({ message, onRetry }) {
  return (
    <div className="notice notice-error" role="alert">
      <TriangleAlert size={20} aria-hidden="true" />
      <span>{message}</span>
      {onRetry && (
        <button type="button" className="button button-ghost" onClick={onRetry}>
          Tentar novamente
        </button>
      )}
    </div>
  )
}

export function Empty({ children }) {
  return <div className="state">{children}</div>
}
