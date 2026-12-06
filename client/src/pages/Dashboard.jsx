import { useEffect, useState } from 'react'
import { api } from '../api.js'

function Bars({ data }) {
  const max = Math.max(1, ...Object.values(data))
  return Object.entries(data).map(([k, v]) => (
    <div className="bar" key={k}>
      <span>{k.replace('_', ' ')}</span>
      <div className="track"><div className="fill" style={{ width: `${(v / max) * 100}%` }} /></div>
      <b>{v}</b>
    </div>
  ))
}

export default function Dashboard() {
  const [s, setS] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => { api('/stats').then(setS).catch((e) => setError(e.message)) }, [])
  if (error) return <p className="error">{error}</p>
  if (!s) return <p>Loading…</p>
  return (
    <div className="card">
      <h2>Public dashboard</h2>
      <div className="kpis">
        <div><b>{s.total}</b>reports</div>
        <div><b>{Math.round(s.resolution_rate * 100)}%</b>resolved</div>
        <div><b>{s.average_days_to_resolve ?? 'n/a'}</b>avg days to resolve</div>
      </div>
      <h3>By status</h3><Bars data={s.by_status} />
      <h3>By category</h3><Bars data={s.by_category} />
    </div>
  )
}
