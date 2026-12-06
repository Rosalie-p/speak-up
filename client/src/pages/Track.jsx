import { useState } from 'react'
import { api } from '../api.js'

export default function Track() {
  const [code, setCode] = useState('')
  const [report, setReport] = useState(null)
  const [error, setError] = useState('')

  async function onSubmit(e) {
    e.preventDefault()
    setError(''); setReport(null)
    try { setReport(await api(`/reports/track/${encodeURIComponent(code.trim())}`)) }
    catch (err) { setError(err.message) }
  }

  return (
    <div className="card">
      <h2>Track a report</h2>
      <form onSubmit={onSubmit} className="row">
        <input placeholder="SU-XXXXXXXX" value={code} onChange={(e) => setCode(e.target.value)} required />
        <button type="submit">Track</button>
      </form>
      {error && <p className="error">{error}</p>}
      {report && <ReportView report={report} />}
    </div>
  )
}

export function ReportView({ report }) {
  return (
    <div>
      <h3>{report.title}</h3>
      <p><span className={`badge ${report.status}`}>{report.status.replace('_', ' ')}</span> {report.county} · {report.category.replace('_', ' ')}</p>
      <h4>History</h4>
      <ul>
        {report.history.map((h, i) => (
          <li key={i}>
            {new Date(h.changed_at).toLocaleString()}: {h.from_status ? `${h.from_status} → ` : ''}{h.to_status}
            {h.note && <em> ({h.note})</em>}
          </li>
        ))}
      </ul>
    </div>
  )
}
