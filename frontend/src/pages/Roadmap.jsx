import { useEffect, useState } from 'react'
import { api } from '../api'

export default function Roadmap() {
  const [data, setData] = useState(null)
  const [open, setOpen] = useState({})
  const [error, setError] = useState('')

  useEffect(() => { api('/roadmap').then(setData).catch((e) => setError(e.message)) }, [])

  async function toggle(step) {
    const done = !step.done
    setData((d) => recompute(d, step.id, done))
    try { await api(`/roadmap/steps/${step.id}?done=${done}`, { method: 'PUT' }) }
    catch (e) { setError(e.message); setData((d) => recompute(d, step.id, !done)) }
  }

  if (error && !data) return <main className="page"><p className="error">{error}</p></main>
  if (!data) return <main className="page"><p className="muted">Loading…</p></main>
  return (
    <main className="page">
      <h1>Job search guide</h1>
      <p><progress max={data.total} value={data.done} aria-label="Steps done" /> {data.done} of {data.total} steps done</p>
      {error && <p className="error">{error}</p>}
      {data.phases.map((p) => (
        <section className="panel" key={p.id}>
          <div className="between"><h2>{p.title}</h2><span className="muted">{p.done_count}/{p.steps.length}</span></div>
          <p className="muted">{p.summary}</p>
          <ul className="guide">
            {p.steps.map((s) => (
              <li key={s.id} className={s.done ? 'done' : ''}>
                <div className="guiderow">
                  <input type="checkbox" id={s.id} checked={s.done} onChange={() => toggle(s)} />
                  <label htmlFor={s.id}>{s.title}</label>
                  <button className="link" onClick={() => setOpen({ ...open, [s.id]: !open[s.id] })}>{open[s.id] ? 'Hide' : 'Details'}</button>
                </div>
                {open[s.id] && (
                  <div className="detail">
                    <p>{s.detail}</p>
                    <ul>{s.tips.map((t) => <li key={t}>{t}</li>)}</ul>
                  </div>
                )}
              </li>
            ))}
          </ul>
        </section>
      ))}
    </main>
  )
}

function recompute(d, id, done) {
  let total = 0
  const phases = d.phases.map((p) => {
    const steps = p.steps.map((s) => (s.id === id ? { ...s, done } : s))
    total += steps.filter((s) => s.done).length
    return { ...p, steps, done_count: steps.filter((s) => s.done).length }
  })
  return { ...d, phases, done: total }
}
