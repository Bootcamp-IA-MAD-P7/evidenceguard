import { useState } from 'react'
import { PlusCircle } from 'lucide-react'
import { createIncident } from '../api/client'

const FIELD_CLASS =
  'w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-emerald-500 focus:outline-none'

// Local date as YYYY-MM-DD. toISOString() would return the UTC date instead.
function today() {
  return new Date().toLocaleDateString('sv-SE')
}

function IncidentForm({ labels, onCreated }) {
  const [eventDate, setEventDate] = useState(today)
  const [category, setCategory] = useState(Object.keys(labels)[0])
  const [description, setDescription] = useState('')
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState(null)
  const [error, setError] = useState(null)

  async function handleSubmit(event) {
    event.preventDefault()
    setSaving(true)
    setMessage(null)
    setError(null)
    try {
      await createIncident({
        event_date: eventDate,
        category,
        description: description.trim(),
      })
      setDescription('')
      setMessage('Incidente guardado. Ya puedes adjuntarle pruebas.')
      onCreated()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5"
    >
      <div className="mb-4 flex items-center gap-2">
        <PlusCircle className="h-4 w-4 text-emerald-400" />
        <h2 className="text-sm font-medium text-slate-300">Registrar un incidente</h2>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block text-xs text-slate-400">
          Fecha de los hechos
          <input
            type="date"
            required
            value={eventDate}
            max={today()}
            onChange={(event) => setEventDate(event.target.value)}
            className={`mt-1 ${FIELD_CLASS}`}
          />
        </label>
        <label className="block text-xs text-slate-400">
          Tipo de acoso
          <select
            value={category}
            onChange={(event) => setCategory(event.target.value)}
            className={`mt-1 ${FIELD_CLASS}`}
          >
            {Object.entries(labels).map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </label>
      </div>

      <label className="mt-4 block text-xs text-slate-400">
        Qué ocurrió
        <textarea
          required
          rows={3}
          value={description}
          onChange={(event) => setDescription(event.target.value)}
          className={`mt-1 ${FIELD_CLASS}`}
        />
      </label>

      <div className="mt-4 flex flex-wrap items-center gap-3">
        <button
          type="submit"
          disabled={!description.trim() || saving}
          className="inline-flex items-center gap-2 rounded-lg bg-emerald-500 px-4 py-2 text-sm font-medium text-slate-950 transition hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-40"
        >
          {saving ? 'Guardando...' : 'Guardar incidente'}
        </button>
        {message && <p className="text-sm text-emerald-300">{message}</p>}
        {error && <p className="text-sm text-red-300">{error}</p>}
      </div>
    </form>
  )
}

export default IncidentForm
