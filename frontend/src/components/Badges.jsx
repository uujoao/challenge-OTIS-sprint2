import { Clock } from 'lucide-react'
import { slaState, slug } from '../utils/format.js'

export const PriorityBadge = ({ value }) => (
  <span className={`badge priority-${slug(value)}`}>{value}</span>
)

export const StatusBadge = ({ value }) => (
  <span className={`badge badge-outline status-${slug(value)}`}>{value}</span>
)

export function SlaTag({ occurrence, now }) {
  const { tone, label } = slaState(occurrence, now)
  return (
    <span className={`sla sla-${tone}`}>
      <Clock size={14} aria-hidden="true" />
      {label}
    </span>
  )
}
