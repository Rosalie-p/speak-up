import { useEffect, useState } from 'react'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import { ReportView } from './Track.jsx'

export default function MyReports() {
  const { token } = useAuth()
  const [reports, setReports] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => { api('/reports/mine', { token }).then(setReports).catch((e) => setError(e.message)) }, [token])
  return (
    <div className="card">
      <h2>My reports</h2>
      <p className="muted">Only reports you chose not to submit anonymously appear here.</p>
      {error && <p className="error">{error}</p>}
      {reports?.length === 0 && <p>No reports yet.</p>}
      {reports?.map((r) => <div key={r.tracking_code}><p className="code">{r.tracking_code}</p><ReportView report={r} /></div>)}
    </div>
  )
}
