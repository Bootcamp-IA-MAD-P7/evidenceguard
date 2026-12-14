import { useEffect, useState } from 'react'
import { Paperclip, ShieldCheck, Upload } from 'lucide-react'
import {
  getEvidence,
  getEvidenceFileUrl,
  uploadEvidence,
  verifyEvidence,
} from '../api/client'

function MediaViewer({ type, url }) {
  if (type === 'audio') return <audio controls src={url} className="w-full" />
  if (type === 'video') return <video controls src={url} className="max-h-96 w-full rounded-lg" />
  return <img src={url} alt="Prueba adjunta" className="max-h-96 rounded-lg" />
}

function EvidenceCard({ item }) {
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  async function handleVerify() {
    setResult(null)
    setError(null)
    try {
      setResult(await verifyEvidence(item.incident_id, item.id))
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <li className="space-y-3 rounded-xl border border-slate-800 bg-slate-950/60 p-4">
      <MediaViewer type={item.media_type} url={getEvidenceFileUrl(item.incident_id, item.id)} />
      {item.transcript && (
        <p className="whitespace-pre-wrap text-sm text-slate-200">{item.transcript}</p>
      )}
      <p className="break-all font-mono text-xs text-slate-500">SHA-256: {item.sha256}</p>
      <button
        type="button"
        onClick={handleVerify}
        className="inline-flex items-center gap-2 rounded-lg bg-emerald-500 px-3 py-1.5 text-sm font-medium text-slate-950 hover:bg-emerald-400"
      >
        <ShieldCheck className="h-4 w-4" />
        Verificar integridad
      </button>
      {result && (
        <p className={`text-sm ${result.intact ? 'text-emerald-300' : 'text-red-300'}`}>
          {result.intact
            ? 'El archivo no ha cambiado desde que se subió.'
            : 'Atención: el archivo ha cambiado desde que se subió.'}
        </p>
      )}
      {error && <p className="text-sm text-red-300">{error}</p>}
    </li>
  )
}

function UploadForm({ incidentId, onUploaded }) {
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState(null)

  async function handleSubmit(event) {
    event.preventDefault()
    const form = event.target
    setUploading(true)
    setError(null)
    try {
      await uploadEvidence(incidentId, file)
      form.reset()
      setFile(null)
      onUploaded()
    } catch (err) {
      setError(err.message)
    } finally {
      setUploading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="mb-4 flex flex-wrap items-center gap-3">
      <input
        type="file"
        accept="audio/*,video/*,image/*"
        onChange={(event) => setFile(event.target.files[0] ?? null)}
        className="text-sm text-slate-400 file:mr-3 file:rounded-lg file:border-0 file:bg-slate-800 file:px-3 file:py-1.5 file:text-slate-200"
      />
      <button
        type="submit"
        disabled={!file || uploading}
        className="inline-flex items-center gap-2 rounded-lg bg-emerald-500 px-3 py-1.5 text-sm font-medium text-slate-950 hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-40"
      >
        <Upload className="h-4 w-4" />
        {uploading ? 'Subiendo y transcribiendo...' : 'Subir prueba'}
      </button>
      {error && <p className="text-sm text-red-300">{error}</p>}
    </form>
  )
}

function EvidencePanel({ incidents, labels }) {
  const [selected, setSelected] = useState(null)
  const [loaded, setLoaded] = useState({ id: null, items: [], error: null })
  const [version, setVersion] = useState(0)
  const incidentId = selected ?? incidents[0]?.id

  // Load the evidence when the incident changes or after an upload.
  useEffect(() => {
    if (!incidentId) return
    let active = true
    getEvidence(incidentId)
      .then((items) => active && setLoaded({ id: incidentId, items, error: null }))
      .catch((err) => active && setLoaded({ id: incidentId, items: [], error: err.message }))
    // Ignore a late answer if the selection has already changed.
    return () => {
      active = false
    }
  }, [incidentId, version])

  const loading = loaded.id !== incidentId

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
      <div className="mb-4 flex items-center gap-2">
        <Paperclip className="h-4 w-4 text-emerald-400" />
        <h2 className="text-sm font-medium text-slate-300">Pruebas del incidente</h2>
      </div>

      <select
        value={incidentId ?? ''}
        onChange={(event) => setSelected(Number(event.target.value))}
        className="mb-4 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-emerald-500 focus:outline-none"
      >
        {incidents.map((incident) => (
          <option key={incident.id} value={incident.id}>
            {incident.event_date} · {labels[incident.category]} ·{' '}
            {incident.description.slice(0, 60)}
          </option>
        ))}
      </select>

      {incidentId && (
        <UploadForm
          key={incidentId}
          incidentId={incidentId}
          onUploaded={() => setVersion((current) => current + 1)}
        />
      )}

      {loading && <p className="text-sm text-slate-500">Cargando pruebas...</p>}
      {!loading && loaded.error && <p className="text-sm text-red-300">{loaded.error}</p>}
      {!loading && !loaded.error && loaded.items.length === 0 && (
        <p className="text-sm text-slate-500">Este incidente no tiene pruebas.</p>
      )}
      {!loading && (
        <ul className="space-y-4">
          {loaded.items.map((item) => (
            <EvidenceCard key={item.id} item={item} />
          ))}
        </ul>
      )}
    </div>
  )
}

export default EvidencePanel
