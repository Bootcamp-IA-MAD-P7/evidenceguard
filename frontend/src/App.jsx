import { useEffect, useState } from 'react'
import { CalendarDays, FileText, Layers, ShieldAlert } from 'lucide-react'
import { getStats } from './api/client'
import StatCard from './components/StatCard'

const CATEGORY_LABELS = {
  vecinal: 'Vecinal',
  laboral: 'Laboral',
  escolar: 'Escolar',
  conduccion: 'Conducción',
  online: 'Online',
}

function StatsGrid({ stats }) {
  const [topKey, topCount] = Object.entries(stats.by_category).sort((a, b) => b[1] - a[1])[0]

  return (
    <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <StatCard icon={FileText} label="Incidentes registrados" value={stats.total} />
      <StatCard
        icon={ShieldAlert}
        label="Tipo más frecuente"
        value={CATEGORY_LABELS[topKey]}
        hint={`${topCount} incidentes`}
      />
      <StatCard icon={Layers} label="Tipos de acoso" value={Object.keys(stats.by_category).length} />
      <StatCard icon={CalendarDays} label="Meses con registros" value={stats.by_month.length} />
    </section>
  )
}

function App() {
  const [stats, setStats] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    getStats()
      .then(setStats)
      .catch((err) => setError(err.message))
  }, [])

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100">
      <div className="mx-auto max-w-6xl px-6 py-10">
        <header className="mb-8">
          <h1 className="text-3xl font-bold text-emerald-400">EvidenceGuard</h1>
          <p className="mt-1 text-slate-400">Panel de seguimiento de casos de acoso</p>
        </header>

        {error && (
          <p className="rounded-xl border border-red-900 bg-red-950/50 p-4 text-red-300">
            No se pudo conectar con la API: {error}
          </p>
        )}

        {!stats && !error && <p className="text-slate-400">Cargando datos...</p>}

        {stats && <StatsGrid stats={stats} />}
      </div>
    </main>
  )
}

export default App
