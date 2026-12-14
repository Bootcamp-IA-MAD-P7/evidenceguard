const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api/v1'

async function request(path) {
  const response = await fetch(`${API_URL}${path}`)
  if (!response.ok) {
    throw new Error(`API error ${response.status} on ${path}`)
  }
  return response.json()
}

export function getHealth() {
  return request('/health')
}

export function getStats() {
  return request('/stats')
}

export function getIncidents() {
  return request('/incidents')
}

async function download(path, params, errorMessage) {
  const response = await fetch(`${API_URL}${path}?${new URLSearchParams(params)}`)
  if (!response.ok) {
    throw new Error(`${errorMessage} (error ${response.status})`)
  }
  return response.blob()
}

export function getReportPdf(params) {
  return download('/reports/pdf', params, 'No se pudo generar el informe')
}

export function getCaseZip(params) {
  return download('/reports/zip', params, 'No se pudo generar el expediente')
}

export function getMessages() {
  return request('/messages')
}

export async function sendChatMessage(message) {
  const response = await fetch(`${API_URL}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message }),
  })
  if (!response.ok) {
    throw new Error(`No se pudo enviar el mensaje (error ${response.status})`)
  }
  const data = await response.json()
  return data.reply
}

export function getEvidence(incidentId) {
  return request(`/incidents/${incidentId}/evidence`)
}

export function getEvidenceFileUrl(incidentId, evidenceId) {
  return `${API_URL}/incidents/${incidentId}/evidence/${evidenceId}/file`
}

export function verifyEvidence(incidentId, evidenceId) {
  return request(`/incidents/${incidentId}/evidence/${evidenceId}/verify`)
}

export async function uploadEvidence(incidentId, file) {
  const form = new FormData()
  form.append('file', file)
  const response = await fetch(`${API_URL}/incidents/${incidentId}/evidence`, {
    method: 'POST',
    body: form,
  })
  if (!response.ok) {
    throw new Error(`No se pudo subir el archivo (error ${response.status})`)
  }
  return response.json()
}

export async function createIncident(incident) {
  const response = await fetch(`${API_URL}/incidents`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(incident),
  })
  if (!response.ok) {
    throw new Error(`No se pudo guardar el incidente (error ${response.status})`)
  }
  return response.json()
}
