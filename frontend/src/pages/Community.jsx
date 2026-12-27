import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'

export default function Community() {
  const [role, setRole] = useState('')
  const [sort, setSort] = useState('score')
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const load = useCallback(() => api(`/community?role=${encodeURIComponent(role)}&sort=${sort}`).then((d) => { setData(d); setError('') }).catch((e) => setError(e.message)), [role, sort])
  useEffect(() => { load() }, [load])

  if (!data) return <main className="page"><p className={error ? 'error' : 'muted'}>{error || 'Loading…'}</p></main>
  // After leaving, a role with nobody left in it can no longer be chosen.
  const roles = role && !data.roles.includes(role) ? [role, ...data.roles] : data.roles
  return (
    <main className="page">
      <h1>Community board</h1>
      <p>See how others are getting ready for their next role. Only people who chose to share are here, and only by nickname.</p>
      <Sharing me={data.me} reload={load} />
      {error && <p className="error" role="alert">{error}</p>}
      <section className="panel">
        <div className="fields">
          <label>Target role<select value={role} onChange={(e) => setRole(e.target.value)}><option value="">All roles</option>{roles.map((r) => <option key={r}>{r}</option>)}</select></label>
          <label>Order by<select value={sort} onChange={(e) => setSort(e.target.value)}><option value="score">Highest score</option><option value="gain">Most improved</option></select></label>
        </div>
        {data.people.length === 0 ? <p className="muted">Nobody is sharing {role ? 'for this role' : ''} yet. You could be the first.</p> : (
          <>
            <p className="muted">{data.count} {data.count === 1 ? 'person' : 'people'} sharing{data.average !== null && `, average score ${data.average}`}</p>
            <div className="tablewrap">
              <table>
                <thead><tr><th>Rank</th><th>Nickname</th><th>Target role</th><th>Score</th><th>Improved by</th><th>Weeks done</th></tr></thead>
                <tbody>
                  {data.people.map((p) => (
                    <tr key={p.nickname} className={p.me ? 'me' : ''}>
                      <td>{p.rank}</td><th scope="row">{p.nickname}{p.me && ' (you)'}</th><td>{p.role}</td><td><b>{p.score}</b></td><td>{p.gain > 0 ? `+${p.gain}` : p.gain}</td><td>{p.weeks_done} of {p.weeks}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
        <p className="muted">Scores are estimates, and people tick off their own progress. Scores for different roles are not directly comparable.</p>
      </section>
    </main>
  )
}

function Sharing({ me, reload }) {
  const [name, setName] = useState('')
  const [editing, setEditing] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function act(call) {
    setBusy(true); setError('')
    try { await call(); setEditing(false); setName(''); await reload() } catch (e) { setError(e.message) } finally { setBusy(false) }
  }
  if (!me.has_plan) return <section className="panel"><h2>Want to join?</h2><p>Make your career plan first. It gives you the score to share.</p><Link className="btn" to="/app/career">Make my plan</Link></section>
  if (me.nickname && !editing) {
    return (
      <section className="panel">
        <h2>You are sharing as {me.nickname}</h2>
        <div className="inline">
          <button className="btn plain" onClick={() => { setName(me.nickname); setEditing(true) }}>Change nickname</button>
          <button className="link red" disabled={busy} onClick={() => act(() => api('/community', { method: 'DELETE' }))}>Stop sharing</button>
        </div>
        {error && <p className="error" role="alert">{error}</p>}
      </section>
    )
  }
  return (
    <form className="panel" onSubmit={(e) => { e.preventDefault(); act(() => api('/community', { method: 'PUT', body: { nickname: name } })) }}>
      <h2>{editing ? 'Change your nickname' : `Share your score of ${me.score}`}</h2>
      <p>Others will see your nickname, target role ({me.role}), score, improvement and weeks done. Your name, email and resume stay private. You can stop at any time.</p>
      <label>Nickname<input value={name} onChange={(e) => setName(e.target.value)} minLength={3} maxLength={20} required autoComplete="off" /></label>
      {error && <p className="error" role="alert">{error}</p>}
      <div className="inline"><button className="btn" disabled={busy}>{editing ? 'Save nickname' : 'Share my score'}</button>{editing && <button type="button" className="link" onClick={() => setEditing(false)}>Cancel</button>}</div>
    </form>
  )
}
