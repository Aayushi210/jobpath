import { useState } from 'react'
import { api } from '../api'
import Modal from './Modal'

export default function AddJob({ onClose, onAdded }) {
  const [f, setF] = useState({ role: '', company: '', location: '', url: '', description: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value })
  async function submit(e) {
    e.preventDefault(); setBusy(true); setError('')
    try { onAdded(await api('/applications', { method: 'POST', body: f })) } catch (err) { setError(err.message); setBusy(false) }
  }
  return (
    <Modal className="box" label="Add a job" onClose={onClose}>
      <form className="stack" onSubmit={submit}>
        <h2>Add a job</h2>
        <p>Found one on LinkedIn, Naukri or a company site? Paste it here and JobPath prepares the application.</p>
        <label>Job title<input required maxLength={160} value={f.role} onChange={set('role')} /></label>
        <label>Company<input required maxLength={160} value={f.company} onChange={set('company')} /></label>
        <label>Location<input maxLength={160} value={f.location} onChange={set('location')} /></label>
        <label>Link to the job<input type="url" value={f.url} onChange={set('url')} placeholder="https://" /></label>
        <label>Job description<textarea rows="7" maxLength={20000} value={f.description} onChange={set('description')} placeholder="Paste the full description to see how your skills compare" /></label>
        {error && <p className="error" role="alert">{error}</p>}
        <button className="btn" disabled={busy}>{busy ? 'Adding…' : 'Add to To do'}</button>
      </form>
    </Modal>
  )
}
