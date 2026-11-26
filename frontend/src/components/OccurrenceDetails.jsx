import { formatDateTime, formatDuration } from '../utils/format.js'
import { PriorityBadge, SlaTag, StatusBadge } from './Badges.jsx'
import Modal from './Modal.jsx'

const Item = ({ label, children }) => (
  <div>
    <dt>{label}</dt>
    <dd>{children}</dd>
  </div>
)

export default function OccurrenceDetails({ occurrence: o, now, onClose }) {
  const timeline = [
    ['Aberta', o.aberta_em],
    ['Despachada', o.despachada_em],
    ['Em atendimento', o.atendimento_em],
    ['Concluída', o.concluida_em],
  ]

  return (
    <Modal title={`${o.codigo} · ${o.tipo}`} onClose={onClose}>
      <div className="tags">
        <PriorityBadge value={o.prioridade} />
        <StatusBadge value={o.status} />
        <SlaTag occurrence={o} now={now} />
      </div>
      <dl className="details">
        <Item label="Edifício">{o.edificio}</Item>
        <Item label="Endereço">{o.endereco} ({o.regiao})</Item>
        <Item label="Elevador">{o.elevador_id} · {o.modelo}</Item>
        <Item label="Canal de origem">{o.canal}</Item>
        <Item label="Técnico">{o.tecnico_nome ?? 'Não atribuído'}</Item>
        <Item label="SLA recomendado">{formatDuration(o.sla_minutos)}</Item>
      </dl>
      <h3>Descrição</h3>
      <p>{o.descricao}</p>
      <h3>Por que esta prioridade?</h3>
      <p>{o.justificativa}</p>
      {o.diagnostico && (
        <>
          <h3>Diagnóstico</h3>
          <p>{o.diagnostico}</p>
          <h3>Solução aplicada</h3>
          <p>{o.solucao}</p>
        </>
      )}
      <h3>Linha do tempo</h3>
      <ol className="timeline">
        {timeline.map(([label, date]) => (
          <li key={label} className={date ? 'done' : ''}>
            <span>{label}</span>
            <time>{formatDateTime(date)}</time>
          </li>
        ))}
      </ol>
    </Modal>
  )
}
