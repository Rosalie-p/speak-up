import { useCallback, useEffect, useState } from 'react'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'

const NEXT = {
  SUBMITTED: ['UNDER_REVIEW', 'DISMISSED'],
  UNDER_REVIEW: ['INVESTIGATING', 'DISMISSED'],
  INVESTIGATING: ['RESOLVED', 'DISMISSED'],
  RESOLVED: [], DISMISSED: [],
}

export default function Officer() {
  const { token } = useAuth()
  const [reports, setReports] = useState([])
  const [filter, setFilter] = useState('')
  const [notes, setNotes] = useState({})
  const [error, setError] = useState('')

  const load = useCallback(() => {
    api(`/reports${filter ? `?status=${filter}` : ''}`, { token }).then(setReports).catch((e) => setError(e.message))
  }, [filter, token])
  useEffect(load, [load])

  async function move(id, status) {
    setError('')
    try {
      await api(`/reports/${id}/status`, { method: 'PATCH', token, body: { status, note: notes[id] || null } })
      load()
    } catch (err) { setError(err.message) }
  }

  return (
    <div className="card">
      <h2>Officer queue</h2>
      <label>Filter
        <select value={filter} onChange={(e) => setFilter(e.target.value)}>
          <option value="">All</option>
          {Object.keys(NEXT).map((s) => <option key={s}>{s}</option>)}
        </select>
      </label>
      {error && <p className="error">{error}</p>}
      {reports.map((r) => (
        <div className="item" key={r.id}>
          <h3>{r.title} <span className={`badge ${r.status}`}>{r.status}</span></h3>
          <p className="muted">{r.tracking_code} · {r.county} · {r.category}</p>
          <p>{r.description}</p>
          {NEXT[r.status].length > 0 && (
            <div className="row">
              <input placeholder="Note (optional)" value={notes[r.id] || ''} onChange={(e) => setNotes({ ...notes, [r.id]: e.target.value })} />
              {NEXT[r.status].map((s) => <button key={s} onClick={() => move(r.id, s)}>{s.replace('_', ' ')}</button>)}
            </div>
          )}
        </div>
      ))}
      {reports.length === 0 && <p>No reports match.</p>}
    </div>
  )
}
