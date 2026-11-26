import { CircleCheck, MapPin, Play, Undo2, UserPlus, UserRound } from 'lucide-react'
import { slug } from '../utils/format.js'
import { PriorityBadge, SlaTag, StatusBadge } from './Badges.jsx'

export default function DispatchCard({ occurrence: o, now, busy, onAssign, onStart, onCancel, onComplete, onDetails }) {
  const urgent = o.prioridade === 'Crítica' && o.status === 'Aberta'

  return (
    <article className={`ticket edge-${slug(o.prioridade)} ${urgent ? 'ticket-urgent' : ''}`}>
      <div className="tags">
        <PriorityBadge value={o.prioridade} />
        <StatusBadge value={o.status} />
        <SlaTag occurrence={o} now={now} />
      </div>
      <h3>{o.tipo} · {o.edificio}</h3>
      <p className="meta">
        <strong>{o.codigo}</strong>
        <span>{o.elevador_id} ({o.modelo})</span>
        <span><MapPin size={14} aria-hidden="true" /> {o.regiao}</span>
        <span><UserRound size={14} aria-hidden="true" /> {o.tecnico_nome ?? 'Sem técnico'}</span>
      </p>
      <p className="description">{o.descricao}</p>

      <div className="ticket-actions">
        <button type="button" className="button button-ghost" onClick={() => onDetails(o)}>Detalhes</button>
        {o.status === 'Aberta' && (
          <button type="button" className={`button ${urgent ? 'button-danger' : 'button-primary'}`} onClick={() => onAssign(o)}>
            <UserPlus size={17} aria-hidden="true" /> Atribuir técnico
          </button>
        )}
        {o.status === 'Em Despacho' && (
          <>
            <button type="button" className="button button-ghost" disabled={busy} onClick={() => onCancel(o)}>
              <Undo2 size={17} aria-hidden="true" /> Cancelar despacho
            </button>
            <button type="button" className="button button-primary" disabled={busy} onClick={() => onStart(o)}>
              <Play size={17} aria-hidden="true" /> Iniciar atendimento
            </button>
          </>
        )}
        {o.status === 'Em Atendimento' && (
          <button type="button" className="button button-success" onClick={() => onComplete(o)}>
            <CircleCheck size={17} aria-hidden="true" /> Concluir chamado
          </button>
        )}
      </div>
    </article>
  )
}
