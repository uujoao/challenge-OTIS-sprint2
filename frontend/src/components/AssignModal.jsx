import { api } from '../api/client.js'
import { Empty } from './Feedback.jsx'
import { Form } from './Form.jsx'
import Modal from './Modal.jsx'

export default function AssignModal({ occurrence, technicians, onDone, onClose }) {
  // Técnicos disponíveis, com os da mesma região no topo
  const sameRegion = (t) => Number(t.regiao === occurrence.regiao)
  const available = technicians
    .filter((t) => t.status === 'Disponível')
    .sort((a, b) => sameRegion(b) - sameRegion(a) || a.nome.localeCompare(b.nome))

  async function submit({ technician }) {
    await api.assign(occurrence.id, Number(technician))
    onDone(`Técnico despachado para ${occurrence.codigo}.`)
  }

  return (
    <Modal title={`Atribuir técnico · ${occurrence.codigo}`} onClose={onClose}>
      <p>{occurrence.tipo} em <strong>{occurrence.edificio}</strong> ({occurrence.regiao})</p>
      {!available.length ? (
        <Empty>Nenhum técnico disponível. Conclua um chamado ou cancele um despacho para liberar a equipe.</Empty>
      ) : (
        <Form onSubmit={submit} onCancel={onClose} submitLabel="Despachar técnico">
          <fieldset className="choices field-wide">
            <legend>Técnicos disponíveis</legend>
            {available.map((t, index) => (
              <label key={t.id} className="choice">
                <input type="radio" name="technician" value={t.id} defaultChecked={index === 0} required />
                <span>
                  <strong>{t.nome}</strong>
                  <small>{t.especialidade} · {t.regiao}</small>
                </span>
                {sameRegion(t) === 1 && <em>Mesma região</em>}
              </label>
            ))}
          </fieldset>
        </Form>
      )}
    </Modal>
  )
}
