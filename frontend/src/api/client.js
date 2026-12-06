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

export async function getReportPdf({ start, end, category }) {
  const params = new URLSearchParams({ start, end, category })
  const response = await fetch(`${API_URL}/reports/pdf?${params}`)
  if (!response.ok) {
    throw new Error(`No se pudo generar el informe (error ${response.status})`)
  }
  return response.blob()
}
