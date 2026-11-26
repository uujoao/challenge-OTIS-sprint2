/** "Em Atendimento" -> "em-atendimento" (usado nas classes CSS) */
export const slug = (text) =>
  text.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase().replace(/[^a-z0-9]+/g, '-')

export const formatDateTime = (iso) =>
  iso
    ? new Date(iso).toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })
    : '—'

export function formatDuration(minutes) {
  if (minutes === null || minutes === undefined) return '—'
  const total = Math.max(0, Math.round(minutes))
  if (total < 60) return `${total} min`
  if (total < 1440) {
    const rest = total % 60
    return rest ? `${Math.floor(total / 60)} h ${rest} min` : `${total / 60} h`
  }
  const hours = Math.floor((total % 1440) / 60)
  return `${Math.floor(total / 1440)} d${hours ? ` ${hours} h` : ''}`
}

/** Situação do prazo de SLA de uma ocorrência */
export function slaState(occurrence, now) {
  if (occurrence.status === 'Concluída') {
    return occurrence.sla_estourado
      ? { tone: 'late', label: 'Concluída fora do SLA' }
      : { tone: 'done', label: 'Concluída no SLA' }
  }
  const remaining = (new Date(occurrence.sla_prazo).getTime() - now) / 60000
  if (remaining < 0) return { tone: 'late', label: `SLA vencido há ${formatDuration(-remaining)}` }
  const warning = remaining <= occurrence.sla_minutos * 0.25
  return { tone: warning ? 'warning' : 'ok', label: `SLA vence em ${formatDuration(remaining)}` }
}
