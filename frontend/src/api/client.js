/** Único ponto do frontend que conversa com a API. */
function resolveBaseUrl() {
  let url = (import.meta.env.VITE_API_URL || 'http://localhost:8000').trim()
  // Evita o erro comum de cadastrar o domínio sem "https://"
  if (!/^https?:\/\//i.test(url)) url = `https://${url}`
  return url.replace(/\/+$/, '')
}

export const API_URL = resolveBaseUrl()

function errorMessage(data, status) {
  const detail = data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    // Erros de validação do FastAPI
    const fields = detail.map((item) => item.loc.at(-1)).join(', ')
    return `Verifique os campos: ${fields}.`
  }
  return `A API respondeu com erro (${status}).`
}

async function request(path, { method = 'GET', body, signal } = {}) {
  let response
  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      signal,
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch (error) {
    if (error.name === 'AbortError') throw error
    throw new Error(`Não foi possível conectar à API em ${API_URL}. Verifique se o backend está no ar.`)
  }

  const data = await response.json().catch(() => null)
  if (!response.ok || data === null) throw new Error(errorMessage(data, response.status))
  return data
}

const post = (path, body) => request(path, { method: 'POST', body })

export const api = {
  getOptions: (signal) => request('/api/opcoes', { signal }),
  getDashboard: (signal) => request('/api/dashboard', { signal }),

  getOccurrences: (filters = {}, signal) => {
    const params = new URLSearchParams(Object.entries(filters).filter(([, value]) => value))
    return request(`/api/ocorrencias?${params}`, { signal })
  },
  createOccurrence: (data) => post('/api/ocorrencias', data),
  assign: (id, technicianId) => post(`/api/ocorrencias/${id}/atribuir`, { tecnico_id: technicianId }),
  cancelDispatch: (id) => post(`/api/ocorrencias/${id}/cancelar-despacho`),
  start: (id) => post(`/api/ocorrencias/${id}/iniciar`),
  complete: (id, report) => post(`/api/ocorrencias/${id}/concluir`, report),

  getTechnicians: (signal) => request('/api/tecnicos', { signal }),
  createTechnician: (data) => post('/api/tecnicos', data),
}
