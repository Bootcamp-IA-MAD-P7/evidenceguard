import { useEffect, useState } from 'react'
import { CalendarDays, FileText, Layers, ShieldAlert } from 'lucide-react'
import { getIncidents, getStats } from './api/client'
import StatCard from './components/StatCard'
import CategoryChart from './components/CategoryChart'
import MonthChart from './components/MonthChart'
import IncidentsTable from './components/IncidentsTable'
import ReportPanel from './components/ReportPanel'
import ChatPanel from './components/ChatPanel'
import EvidencePanel from './components/EvidencePanel'
import IncidentForm from './components/IncidentForm'
 
const CATEGORY_LABELS = {
  vecinal: 'Vecinal',
  laboral: 'Laboral',
  escolar: 'Escolar',
  conduccion: 'Conducción',
  online: 'Online',
}
 
function toCategoryData(byCategory) {
  return Object.entries(byCategory).map(([key, count]) => ({
    name: CATEGORY_LABELS[key] ?? key,
    count,
  }))
}
 
function toMonthData(byMonth) {
  return byMonth.map(({ month, count }) => ({
    label: new Date(`${month}-01T00:00:00`).toLocaleDateString('es-ES', {
      month: 'short',
      year: 'numeric',
    }),
    count,
  }))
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
  const [incidents, setIncidents] = useState([])
  const [version, setVersion] = useState(0)
 
  // Load the data on start and again after a new incident is saved.
  useEffect(() => {
    Promise.all([getStats(), getIncidents()])
      .then(([statsData, incidentsData]) => {
        setStats(statsData)
        setIncidents(incidentsData)
      })
      .catch((err) => setError(err.message))
  }, [version])
 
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
 
        {stats && (
          <div className="space-y-6">
            <StatsGrid stats={stats} />
            <section className="grid gap-6 lg:grid-cols-2">
              <CategoryChart data={toCategoryData(stats.by_category)} />
              <MonthChart data={toMonthData(stats.by_month)} />
            </section>
            <IncidentForm
              labels={CATEGORY_LABELS}
              onCreated={() => setVersion((current) => current + 1)}
            />
            <EvidencePanel incidents={incidents} labels={CATEGORY_LABELS} />
            <ChatPanel />
            <ReportPanel key={incidents.length} incidents={incidents} labels={CATEGORY_LABELS} />
            <IncidentsTable incidents={incidents} labels={CATEGORY_LABELS} />
          </div>
        )}
      </div>
    </main>
  )
}
 
export default App


