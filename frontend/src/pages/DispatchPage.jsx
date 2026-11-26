import { useCallback, useState } from 'react'
import { CircleCheck } from 'lucide-react'
import { api } from '../api/client.js'
import AssignModal from '../components/AssignModal.jsx'
import CompleteModal from '../components/CompleteModal.jsx'
import CriticalAlert from '../components/CriticalAlert.jsx'
import DispatchCard from '../components/DispatchCard.jsx'
import { Empty, ErrorBox, Loading } from '../components/Feedback.jsx'
import OccurrenceDetails from '../components/OccurrenceDetails.jsx'
import PageHeader from '../components/PageHeader.jsx'
import TechnicianPanel from '../components/TechnicianPanel.jsx'
import { useApi } from '../hooks/useApi.js'
import { useNow } from '../hooks/useNow.js'

const TABS = [
  { label: 'Ativas', match: (o) => o.status !== 'Concluída' },
  { label: 'Aberta', match: (o) => o.status === 'Aberta' },
  { label: 'Em Despacho', match: (o) => o.status === 'Em Despacho' },
  { label: 'Em Atendimento', match: (o) => o.status === 'Em Atendimento' },
  { label: 'Concluída', match: (o) => o.status === 'Concluída' },
]

export default function DispatchPage() {
  const now = useNow()
  // A API já devolve a fila ordenada por criticidade e prazo de SLA
  const fetchQueue = useCallback((signal) => api.getOccurrences({ ordenar: 'prioridade' }, signal), [])
  const queue = useApi(fetchQueue, 10000)
  const team = useApi(api.getTechnicians, 10000)

  const [tab, setTab] = useState(TABS[0])
  const [modal, setModal] = useState(null) // { type, occurrence }
  const [message, setMessage] = useState(null)
  const [actionError, setActionError] = useState(null)
  const [busy, setBusy] = useState(false)

  function refresh(text) {
    setModal(null)
    setActionError(null)
    setMessage(text)
    queue.reload()
    team.reload()
  }

  async function runAction(action, successText) {
    setBusy(true)
    setActionError(null)
    try {
      await action()
      refresh(successText)
    } catch (error) {
      setActionError(error.message)
      setMessage(null)
      queue.reload()
      team.reload()
    } finally {
      setBusy(false)
    }
  }

  const open = (type) => (occurrence) => setModal({ type, occurrence })
  const close = () => setModal(null)
  const error = queue.error || team.error
  const visible = queue.data?.filter(tab.match) ?? []

  return (
    <>
      <PageHeader title="Despacho e Técnicos de Campo" subtitle="Fila operacional ordenada por criticidade" />
      <CriticalAlert occurrences={queue.data} />

      {error && <ErrorBox message={error} onRetry={() => { queue.reload(); team.reload() }} />}
      {actionError && <ErrorBox message={actionError} />}
      {message && (
        <div className="notice notice-success" role="status">
          <CircleCheck size={20} aria-hidden="true" />
          <span>{message}</span>
          <button type="button" className="button button-ghost" onClick={() => setMessage(null)}>Dispensar</button>
        </div>
      )}

      {!queue.data || !team.data ? (
        !error && <Loading />
      ) : (
        <div className="dispatch">
          <section>
            <div className="tabs" role="group" aria-label="Filtrar fila">
              {TABS.map((item) => (
                <button key={item.label} type="button" aria-pressed={tab === item} onClick={() => setTab(item)}>
                  {item.label} <span>{queue.data.filter(item.match).length}</span>
                </button>
              ))}
            </div>
            {!visible.length && <Empty>Nenhum chamado nesta etapa.</Empty>}
            {visible.map((o) => (
              <DispatchCard
                key={o.id}
                occurrence={o}
                now={now}
                busy={busy}
                onAssign={open('assign')}
                onComplete={open('complete')}
                onDetails={open('details')}
                onStart={() => runAction(() => api.start(o.id), `Atendimento de ${o.codigo} iniciado.`)}
                onCancel={() => runAction(() => api.cancelDispatch(o.id), `Despacho de ${o.codigo} cancelado.`)}
              />
            ))}
          </section>
          <TechnicianPanel technicians={team.data} onCreated={refresh} />
        </div>
      )}

      {modal?.type === 'assign' && (
        <AssignModal occurrence={modal.occurrence} technicians={team.data} onDone={refresh} onClose={close} />
      )}
      {modal?.type === 'complete' && (
        <CompleteModal occurrence={modal.occurrence} onDone={refresh} onClose={close} />
      )}
      {modal?.type === 'details' && (
        <OccurrenceDetails occurrence={modal.occurrence} now={now} onClose={close} />
      )}
    </>
  )
}
