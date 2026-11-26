import { api } from '../api/client.js'
import { Field, Form } from './Form.jsx'
import Modal from './Modal.jsx'

export default function CompleteModal({ occurrence, onDone, onClose }) {
  async function submit(report) {
    await api.complete(occurrence.id, report)
    onDone(`Chamado ${occurrence.codigo} concluído.`)
  }

  return (
    <Modal title={`Concluir chamado · ${occurrence.codigo}`} onClose={onClose}>
      <p>{occurrence.descricao}</p>
      <Form onSubmit={submit} onCancel={onClose} submitLabel="Registrar e concluir">
        <Field label="Diagnóstico técnico" wide>
          <textarea name="diagnostico" required minLength={5} maxLength={1000} rows={3} placeholder="Causa identificada" />
        </Field>
        <Field label="Solução aplicada" wide>
          <textarea name="solucao" required minLength={5} maxLength={1000} rows={3} placeholder="O que foi feito e testado" />
        </Field>
      </Form>
    </Modal>
  )
}
