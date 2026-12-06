import { useMemo, useState } from 'react'
import { Download, FileText } from 'lucide-react'
import { getReportPdf } from '../api/client'

const FIELD_CLASS =
  'w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200 focus:border-emerald-500 focus:outline-none'

function ReportPanel({ incidents, labels }) {
  const dates = incidents.map((item) => item.event_date).sort()
  const [category, setCategory] = useState(Object.keys(labels)[0])
  const [start, setStart] = useState(dates[0] ?? '')
  const [end, setEnd] = useState(dates[dates.length - 1] ?? '')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  // Incidents the report will contain, so the user sees it before downloading.
  const matching = useMemo(
    () =>
      incidents.filter(
        (item) => item.category === category && item.event_date >= start && item.event_date <= end,
      ).length,
    [incidents, category, start, end],
  )

  const invalidRange = !start || !end || start > end

  async function handleDownload() {
    setLoading(true)
    setError(null)
    try {
      const blob = await getReportPdf({ start, end, category })
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `evidenceguard_informe_${category}_${start}_${end}.pdf`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      // Wait before releasing the URL so the browser can finish the download.
      setTimeout(() => URL.revokeObjectURL(url), 60_000)  
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
      <div className="mb-4 flex items-center gap-2">
        <FileText className="h-4 w-4 text-emerald-400" />
        <h2 className="text-sm font-medium text-slate-300">Informe PDF por tipo de acoso</h2>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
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
        <label className="block text-xs text-slate-400">
          Desde
          <input
            type="date"
            value={start}
            max={end || undefined}
            onChange={(event) => setStart(event.target.value)}
            className={`mt-1 ${FIELD_CLASS}`}
          />
        </label>
        <label className="block text-xs text-slate-400">
          Hasta
          <input
            type="date"
            value={end}
            min={start || undefined}
            onChange={(event) => setEnd(event.target.value)}
            className={`mt-1 ${FIELD_CLASS}`}
          />
        </label>
      </div>

      <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
        <p className="text-sm text-slate-400">
          {invalidRange
            ? 'Elige un rango de fechas válido.'
            : `El informe incluirá ${matching} ${matching === 1 ? 'incidente' : 'incidentes'}.`}
        </p>
        <button
          type="button"
          onClick={handleDownload}
          disabled={invalidRange || matching === 0 || loading}
          className="inline-flex items-center gap-2 rounded-lg bg-emerald-500 px-4 py-2 text-sm font-medium text-slate-950 transition hover:bg-emerald-400 disabled:cursor-not-allowed disabled:opacity-40"
        >
          <Download className="h-4 w-4" />
          {loading ? 'Generando...' : 'Descargar informe PDF'}
        </button>
      </div>

      {error && <p className="mt-3 text-sm text-red-300">{error}</p>}
    </div>
  )
}

export default ReportPanel
