import { useState } from 'react'
import { Plus } from 'lucide-react'
import { api } from '../api/client.js'
import { useOptions } from '../hooks/useOptions.js'
import { slug } from '../utils/format.js'
import { Field, Form, Select } from './Form.jsx'
import Modal from './Modal.jsx'

export default function TechnicianPanel({ technicians, onCreated }) {
  const options = useOptions()
  const [creating, setCreating] = useState(false)
  const available = technicians.filter((t) => t.status === 'Disponível').length

  async function submit(values) {
    await api.createTechnician(values)
    setCreating(false)
    onCreated('Técnico cadastrado.')
  }

  return (
    <section className="panel technicians">
      <header className="panel-header">
        <div>
          <h2>Técnicos de campo</h2>
          <p>{available} de {technicians.length} disponíveis</p>
        </div>
        <button type="button" className="button button-ghost" onClick={() => setCreating(true)}>
          <Plus size={17} aria-hidden="true" /> Novo
        </button>
      </header>
      <ul>
        {technicians.map((t) => (
          <li key={t.id}>
            <span className="avatar" aria-hidden="true">
              {t.nome.split(' ').map((part) => part[0]).slice(0, 2).join('')}
            </span>
            <div>
              <strong>{t.nome}</strong>
              <small>{t.especialidade} · {t.regiao}</small>
              <span className={`dot tech-${slug(t.status)}`}>
                {t.status}{t.ocorrencia_edificio && ` · ${t.ocorrencia_edificio}`}
              </span>
            </div>
          </li>
        ))}
      </ul>

      {creating && (
        <Modal title="Cadastrar técnico" onClose={() => setCreating(false)}>
          <Form onSubmit={submit} onCancel={() => setCreating(false)} submitLabel="Cadastrar">
            <Field label="Nome completo" wide>
              <input name="nome" required minLength={3} maxLength={100} />
            </Field>
            <Field label="Especialidade">
              <Select name="especialidade" required options={options.especialidades} />
            </Field>
            <Field label="Região">
              <Select name="regiao" required options={options.regioes} />
            </Field>
          </Form>
        </Modal>
      )}
    </section>
  )
}
