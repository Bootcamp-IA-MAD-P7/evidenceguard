import { useMemo, useState } from 'react'

const CATEGORY_STYLES = {
  vecinal: 'bg-emerald-500/10 text-emerald-300 ring-emerald-500/30',
  laboral: 'bg-sky-500/10 text-sky-300 ring-sky-500/30',
  escolar: 'bg-amber-500/10 text-amber-300 ring-amber-500/30',
  conduccion: 'bg-rose-500/10 text-rose-300 ring-rose-500/30',
  online: 'bg-violet-500/10 text-violet-300 ring-violet-500/30',
}

function formatDate(isoDate) {
  return new Date(`${isoDate}T00:00:00`).toLocaleDateString('es-ES', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })
}

function IncidentsTable({ incidents, labels }) {
  const [category, setCategory] = useState('all')

  const visible = useMemo(() => {
    const filtered =
      category === 'all' ? incidents : incidents.filter((item) => item.category === category)
    return [...filtered].sort((a, b) => b.event_date.localeCompare(a.event_date))
  }, [incidents, category])

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-sm font-medium text-slate-300">
          Registro de incidentes <span className="text-slate-500">({visible.length})</span>
        </h2>
        <select
          value={category}
          onChange={(event) => setCategory(event.target.value)}
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-sm text-slate-200 focus:border-emerald-500 focus:outline-none"
        >
          <option value="all">Todos los tipos</option>
          {Object.entries(labels).map(([key, label]) => (
            <option key={key} value={key}>
              {label}
            </option>
          ))}
        </select>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-800 text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th className="py-2 pr-4 font-medium">Fecha</th>
              <th className="py-2 pr-4 font-medium">Tipo</th>
              <th className="py-2 font-medium">Descripción</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {visible.map((incident) => (
              <tr key={incident.id} className="hover:bg-slate-800/40">
                <td className="whitespace-nowrap py-3 pr-4 text-slate-400">
                  {formatDate(incident.event_date)}
                </td>
                <td className="py-3 pr-4">
                  <span
                    className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ${CATEGORY_STYLES[incident.category]}`}
                  >
                    {labels[incident.category] ?? incident.category}
                  </span>
                </td>
                <td className="py-3 text-slate-200">{incident.description}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default IncidentsTable
