import { useCallback, useEffect, useState } from 'react'
import { CircleCheck, Plus, Search, Siren } from 'lucide-react'
import { api } from '../api/client.js'
import { PriorityBadge, SlaTag, StatusBadge } from '../components/Badges.jsx'
import CriticalAlert from '../components/CriticalAlert.jsx'
import { Empty, ErrorBox, Loading } from '../components/Feedback.jsx'
import { Select } from '../components/Form.jsx'
import Modal from '../components/Modal.jsx'
import OccurrenceDetails from '../components/OccurrenceDetails.jsx'
import OccurrenceForm from '../components/OccurrenceForm.jsx'
import PageHeader from '../components/PageHeader.jsx'
import { useApi } from '../hooks/useApi.js'
import { useNow } from '../hooks/useNow.js'
import { useOptions } from '../hooks/useOptions.js'
import { formatDateTime, formatDuration, slug } from '../utils/format.js'

const NO_FILTERS = { busca: '', status: '', prioridade: '' }
const fetchCritical = (signal) => api.getOccurrences({ prioridade: 'Crítica' }, signal)

export default function OccurrencesPage() {
  const options = useOptions()
  const now = useNow()
  const [filters, setFilters] = useState(NO_FILTERS)
  const [search, setSearch] = useState('')
  const [creating, setCreating] = useState(false)
  const [created, setCreated] = useState(null)
  const [selected, setSelected] = useState(null)

  // Espera o usuário parar de digitar antes de consultar a API
  useEffect(() => {
    const timer = setTimeout(() => setFilters((current) => ({ ...current, busca: search })), 300)
    return () => clearTimeout(timer)
  }, [search])

  const fetchList = useCallback((signal) => api.getOccurrences(filters, signal), [filters])
  const list = useApi(fetchList)
  const critical = useApi(fetchCritical)

  const setFilter = (name) => (event) => setFilters({ ...filters, [name]: event.target.value })
  const hasFilters = search || filters.status || filters.prioridade

  function clearFilters() {
    setSearch('')
    setFilters(NO_FILTERS)
  }

  function handleCreated(occurrence) {
    setCreating(false)
    setCreated(occurrence)
    list.reload()
    critical.reload()
  }

  return (
    <>
      <PageHeader title="Central de Ocorrências" subtitle="Registro e triagem inteligente de incidentes">
        <button type="button" className="button button-primary" onClick={() => setCreating(true)}>
          <Plus size={18} aria-hidden="true" /> Nova ocorrência
        </button>
      </PageHeader>

      <CriticalAlert occurrences={critical.data} />

      {created && (
        <div className={`notice ${created.prioridade === 'Crítica' ? 'notice-critical' : 'notice-success'}`} role="status">
          {created.prioridade === 'Crítica' ? <Siren size={22} /> : <CircleCheck size={22} />}
          <span>
            <strong>{created.codigo} registrada com prioridade {created.prioridade}</strong> · SLA de{' '}
            {formatDuration(created.sla_minutos)}. {created.justificativa}
          </span>
          <button type="button" className="button button-ghost" onClick={() => setCreated(null)}>Dispensar</button>
        </div>
      )}

      <section className="filters" aria-label="Filtros">
        <label className="search">
          <Search size={18} aria-hidden="true" />
          <input type="search" value={search} onChange={(e) => setSearch(e.target.value)}
            placeholder="Buscar por edifício" aria-label="Buscar por edifício" />
        </label>
        <Select aria-label="Status" placeholder="Todos os status" options={options.status}
          value={filters.status} onChange={setFilter('status')} />
        <Select aria-label="Prioridade" placeholder="Todas as prioridades" options={options.prioridades}
          value={filters.prioridade} onChange={setFilter('prioridade')} />
        {hasFilters && (
          <button type="button" className="button button-ghost" onClick={clearFilters}>Limpar</button>
        )}
      </section>

      {list.error && <ErrorBox message={list.error} onRetry={list.reload} />}
      {!list.data ? (
        !list.error && <Loading />
      ) : !list.data.length ? (
        <Empty>Nenhuma ocorrência encontrada com esses filtros.</Empty>
      ) : (
        <section className="panel table-wrapper">
          <table className="table">
            <thead>
              <tr>
                <th>Ocorrência</th><th>Edifício</th><th>Prioridade</th><th>Status</th><th>SLA</th><th>Abertura</th>
              </tr>
            </thead>
            <tbody>
              {list.data.map((o) => (
                <tr key={o.id} className={`edge-${slug(o.prioridade)}`} onClick={() => setSelected(o)}>
                  <td data-label="Ocorrência">
                    <button type="button" className="link" onClick={() => setSelected(o)}>{o.codigo}</button>
                    <small>{o.tipo} · {o.canal}</small>
                  </td>
                  <td data-label="Edifício">
                    <strong>{o.edificio}</strong>
                    <small>{o.elevador_id} · {o.regiao}</small>
                  </td>
                  <td data-label="Prioridade"><PriorityBadge value={o.prioridade} /></td>
                  <td data-label="Status"><StatusBadge value={o.status} /></td>
                  <td data-label="SLA"><SlaTag occurrence={o} now={now} /></td>
                  <td data-label="Abertura">{formatDateTime(o.aberta_em)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      {creating && (
        <Modal title="Nova ocorrência" onClose={() => setCreating(false)}>
          <OccurrenceForm onCreated={handleCreated} onCancel={() => setCreating(false)} />
        </Modal>
      )}
      {selected && <OccurrenceDetails occurrence={selected} now={now} onClose={() => setSelected(null)} />}
    </>
  )
}
