import { useState } from 'react'
import { api } from '../api'

export default function JobFinder({ hunt }) {
  const [q, setQ] = useState({ role: hunt.roles[0] || '', location: hunt.rules.cities?.[0] || '', remote: false, experience_years: Math.floor(hunt.answers.experience) || '' })
  const [links, setLinks] = useState(null)
  const [error, setError] = useState('')

  async function search(e) {
    e.preventDefault(); setError('')
    const p = new URLSearchParams({ role: q.role, location: q.location, remote: q.remote })
    if (q.experience_years !== '') p.set('experience_years', q.experience_years)
    try { setLinks((await api(`/jobs/links?${p}`)).links) } catch (err) { setError(err.message); setLinks(null) }
  }
  return (
    <main className="page">
      <h1>Search job sites</h1>
      <p>LinkedIn, Naukri and most big sites don’t share their listings with other apps. Open your search on each one here, then add the jobs you like to your board.</p>
      <form className="panel" onSubmit={search}>
        <div className="fields">
          <label>Role<input required minLength={2} list="roles" value={q.role} onChange={(e) => setQ({ ...q, role: e.target.value })} /><datalist id="roles">{hunt.roles.map((r) => <option key={r} value={r} />)}</datalist></label>
          <label>City<input value={q.location} onChange={(e) => setQ({ ...q, location: e.target.value })} /></label>
          <label>Years of experience<input type="number" min="0" max="40" value={q.experience_years} onChange={(e) => setQ({ ...q, experience_years: e.target.value })} /></label>
          <label className="check end"><input type="checkbox" checked={q.remote} onChange={(e) => setQ({ ...q, remote: e.target.checked })} />Remote only</label>
        </div>
        <button className="btn">Show searches</button>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      {links && <ul className="sites">{links.map((l) => <li key={l.site}><a href={l.url} target="_blank" rel="noopener noreferrer">{l.site.replace('X-ray: ', '').replace('Remote boards (remoteok)', 'Remote OK')}</a></li>)}</ul>}
    </main>
  )
}
