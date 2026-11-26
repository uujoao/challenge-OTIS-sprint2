import { Siren } from 'lucide-react'

/** Faixa vermelha exibida enquanto houver chamado crítico não concluído. */
export default function CriticalAlert({ occurrences }) {
  const active = (occurrences ?? []).filter((o) => o.prioridade === 'Crítica' && o.status !== 'Concluída')
  if (!active.length) return null

  const trapped = active.filter((o) => o.tipo === 'Passageiro Preso').length
  const waiting = active.filter((o) => o.status === 'Aberta').length

  return (
    <div className="critical-alert" role="alert">
      <Siren size={26} aria-hidden="true" />
      <div>
        <strong>
          {active.length} {active.length === 1 ? 'chamado crítico ativo' : 'chamados críticos ativos'}
        </strong>
        <span>
          {trapped} com passageiro preso · {waiting} aguardando técnico
        </span>
      </div>
    </div>
  )
}
