import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'

export const CATEGORIES = {
  CORRUPTION: 'Corruption', ABUSE_OF_POWER: 'Abuse of power', POOR_SERVICE: 'Poor public service',
  POLICE_CONDUCT: 'Police conduct', OTHER: 'Other',
}

export default function Submit() {
  const { user, token } = useAuth()
  const [form, setForm] = useState({ title: '', description: '', category: 'CORRUPTION', county: '', anonymous: true })
  const [error, setError] = useState('')
  const [done, setDone] = useState(null)
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.type === 'checkbox' ? e.target.checked : e.target.value })

  async function onSubmit(e) {
    e.preventDefault()
    setError('')
    try {
      setDone(await api('/reports', { method: 'POST', body: form, token }))
    } catch (err) { setError(err.message) }
  }

  if (done) return (
    <div className="card">
      <h2>Report received</h2>
      <p>Save your tracking code. It is the only way to follow this report if you are anonymous.</p>
      <p className="code">{done.tracking_code}</p>
      <Link to="/track">Track a report</Link>
    </div>
  )

  return (
    <form className="card" onSubmit={onSubmit}>
      <h2>Report a concern</h2>
      <label>Title<input value={form.title} onChange={set('title')} required minLength={5} /></label>
      <label>What happened?<textarea rows={5} value={form.description} onChange={set('description')} required minLength={10} /></label>
      <label>Category
        <select value={form.category} onChange={set('category')}>
          {Object.entries(CATEGORIES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select>
      </label>
      <label>County<input value={form.county} onChange={set('county')} required /></label>
      {user
        ? <label className="row"><input type="checkbox" checked={form.anonymous} onChange={set('anonymous')} /> Submit anonymously (your account will not be linked)</label>
        : <p className="muted">You are not logged in, so this report will be anonymous.</p>}
      {error && <p className="error">{error}</p>}
      <button type="submit">Submit report</button>
    </form>
  )
}
