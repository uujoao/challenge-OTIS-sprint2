import { useState } from 'react'
import { Siren, Info } from 'lucide-react'
import { api } from '../api/client.js'
import { useOptions } from '../hooks/useOptions.js'
import { formatDuration } from '../utils/format.js'
import { Field, Form, Select } from './Form.jsx'

const MODELS = ['Gen2', 'Gen3', 'SkyRise', 'Escada rolante Link']

export default function OccurrenceForm({ onCreated, onCancel }) {
  const options = useOptions()
  const [type, setType] = useState('')
  const rule = options.regras[type]

  async function submit(values) {
    onCreated(await api.createOccurrence(values))
  }

  return (
    <Form onSubmit={submit} onCancel={onCancel} submitLabel="Registrar ocorrência">
      <Field label="Cliente / Edifício">
        <input name="edificio" required minLength={2} maxLength={120} placeholder="Ex.: Edifício Aurora Paulista" />
      </Field>
      <Field label="Região">
        <Select name="regiao" required options={options.regioes} />
      </Field>
      <Field label="Endereço" wide>
        <input name="endereco" required minLength={3} maxLength={200} placeholder="Rua, número e bairro" />
      </Field>
      <Field label="ID do elevador">
        <input name="elevador_id" required maxLength={40} placeholder="Ex.: ELV-02" />
      </Field>
      <Field label="Modelo">
        <input name="modelo" required maxLength={60} list="models" placeholder="Ex.: Gen2" />
        <datalist id="models">
          {MODELS.map((model) => <option key={model} value={model} />)}
        </datalist>
      </Field>
      <Field label="Tipo de ocorrência">
        <Select name="tipo" required options={options.tipos} value={type} onChange={(e) => setType(e.target.value)} />
      </Field>
      <Field label="Canal de origem">
        <Select name="canal" required options={options.canais} />
      </Field>

      {rule && (
        <div className={`notice field-wide ${rule.prioridade === 'Crítica' ? 'notice-critical' : 'notice-info'}`} role="status">
          {rule.prioridade === 'Crítica' ? <Siren size={20} /> : <Info size={20} />}
          <span>
            Prioridade base <strong>{rule.prioridade}</strong>, SLA de até {formatDuration(rule.sla_minutos)}.
            {rule.prioridade !== 'Crítica' && ' O sistema pode elevar a prioridade ao registrar.'}
          </span>
        </div>
      )}

      <Field label="Descrição" wide>
        <textarea name="descricao" required minLength={5} maxLength={1000} rows={4}
          placeholder="O que está acontecendo? Informe andar, pessoas envolvidas e sinais de risco." />
      </Field>
    </Form>
  )
}
