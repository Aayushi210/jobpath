import { useCallback, useEffect, useRef, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { DEMO, api } from '../api'
import JobPanel, { OUTCOMES } from '../components/JobPanel'
import AddJob from '../components/AddJob'

export const LANES = [
  { id: 'todo', title: 'To do', status: 'saved', has: ['saved'], empty: 'New matches land here. Find jobs now, or add one you found yourself.' },
  { id: 'doing', title: 'In progress', status: 'applying', has: ['applying'], empty: 'Start a job from To do and it moves here until you submit it.' },
  { id: 'done', title: 'Finished', status: 'applied', has: Object.keys(OUTCOMES), empty: 'Applications you have submitted stay here with their results.' },
]

export default function Board({ hunt, setHunt }) {
  const [cards, setCards] = useState(null)
  const [open, setOpen] = useState(null)
  const [adding, setAdding] = useState(false)
  const [error, setError] = useState('')
  const [running, setRunning] = useState(false)
  const [filter, setFilter] = useState('')
  const [fresh, setFresh] = useState(false)
  const [over, setOver] = useState('')
  const [said, setSaid] = useState('')
  const drag = useRef(null)
  const started = useRef(false)
  const { state } = useLocation()

  const load = useCallback(() => api('/applications').then((d) => setCards(d.applications)).catch((e) => setError(e.message)), [])

  const run = useCallback(async () => {
    setRunning(true); setError('')
    try { await api('/hunt/run', { method: 'POST' }); setHunt(await api('/hunt')); await load() }
    catch (e) { setError(e.message) } finally { setRunning(false) }
  }, [load, setHunt])

  useEffect(() => {
    load()
    // First visit straight after setup: look for jobs without another click.
    if (state?.run && !started.current) { started.current = true; window.history.replaceState({}, ''); run() }
  }, [load, run, state])

  const replace = (c) => setCards((all) => all.map((x) => (x.id === c.id ? { ...x, ...c } : x)))

  async function move(card, lane) {
    if (lane.has.includes(card.status)) return
    replace({ ...card, status: lane.status })
    setSaid(`${card.role} moved to ${lane.title}`)
    try { replace(await api(`/applications/${card.id}`, { method: 'PATCH', body: { status: lane.status } })) }
    catch (e) { setError(e.message); replace(card) }
  }

  const q = filter.trim().toLowerCase()
  const shown = (cards || []).filter((c) => (!fresh || isNew(c)) && (!q || `${c.role} ${c.company} ${c.location}`.toLowerCase().includes(q)))
  return (
    <main className="boardpage">
      <div className="boardhead">
        <h1>Your board</h1>
        <label className="filter"><span className="sr">Filter cards</span><input type="search" placeholder="Filter by role or company" value={filter} onChange={(e) => setFilter(e.target.value)} /></label>
        <label className="check"><input type="checkbox" checked={fresh} onChange={(e) => setFresh(e.target.checked)} />Posted in last 24 hours</label>
        <button className="btn plain" onClick={() => setAdding(true)}>Add a job</button>
        <button className="btn" onClick={run} disabled={running}>{running ? 'Looking for jobs…' : 'Find jobs now'}</button>
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      <RunNote hunt={hunt} running={running} />
      <p className="sr" role="status">{said}</p>
      {!cards ? !error && <p className="muted">Loading your board…</p> : (
        <div className="board">
          {LANES.map((lane) => {
            const list = shown.filter((c) => lane.has.includes(c.status)).sort((a, b) => (lane.id === 'todo' ? (b.match?.score || 0) - (a.match?.score || 0) : 0))
            return (
              <section key={lane.id} className={`lane ${lane.id}${over === lane.id ? ' over' : ''}`} aria-label={lane.title}
                onDragOver={(e) => { e.preventDefault(); setOver(lane.id) }} onDragLeave={(e) => { if (!e.currentTarget.contains(e.relatedTarget)) setOver('') }}
                onDrop={(e) => { e.preventDefault(); setOver(''); if (drag.current) move(drag.current, lane); drag.current = null }}>
                <h2>{lane.title}<span>{list.length}</span></h2>
                {list.map((c) => (
                  <article key={c.id} className="job" draggable onDragStart={(e) => { drag.current = c; e.dataTransfer.effectAllowed = 'move'; e.dataTransfer.setData('text/plain', c.role) }} onDragEnd={() => setOver('')}>
                    <button className="jobopen" onClick={() => setOpen(c.id)}><b>{c.role}</b><span>{c.company}</span></button>
                    <CardFacts c={c} lane={lane.id} />
                  </article>
                ))}
                {!list.length && <p className="empty">{q || fresh ? 'No cards match your filter.' : lane.empty}</p>}
              </section>
            )
          })}
        </div>
      )}
      {open && <JobPanel id={open} hunt={hunt} onClose={() => setOpen(null)} onChange={replace} onRemoved={(id) => { setCards((all) => all.filter((x) => x.id !== id)); setOpen(null) }} />}
      {adding && <AddJob onClose={() => setAdding(false)} onAdded={(c) => { setCards((all) => [c, ...all]); setAdding(false); setOpen(c.id) }} />}
    </main>
  )
}

const hoursOld = (c) => (Date.now() - new Date(c.posted_at)) / 36e5
const isNew = (c) => !!c.posted_at && hoursOld(c) <= 24
function posted(c) {
  const h = Math.floor(hoursOld(c))
  if (h < 1) return 'Posted less than an hour ago'
  if (h < 24) return `Posted ${h} ${h === 1 ? 'hour' : 'hours'} ago`
  const d = Math.floor(h / 24)
  return `Posted ${d} ${d === 1 ? 'day' : 'days'} ago`
}

function CardFacts({ c, lane }) {
  const today = new Date().toLocaleDateString('en-CA')
  const n = c.match?.matched?.length, all = n + c.match?.missing?.length
  return (
    <>
      <p className="where">{[c.location, c.source !== 'You' && `from ${c.source}`].filter(Boolean).join(', ')}</p>
      {lane !== 'done' && c.posted_at && <p className={isNew(c) ? 'fresh' : 'where'}>{posted(c)}</p>}
      {lane !== 'done' && all > 0 && <p className="skillsline"><meter min="0" max={all} value={n} aria-hidden="true" />{n} of {all} skills match</p>}
      {lane === 'done' && <p className={`outcome ${c.status}`}>{OUTCOMES[c.status]}</p>}
      {c.follow_up && !['rejected', 'withdrawn', 'offer'].includes(c.status) && <p className={c.follow_up <= today ? 'due' : 'where'}>{c.follow_up <= today ? 'Follow up now' : `Follow up on ${new Date(`${c.follow_up}T00:00`).toLocaleDateString(undefined, { day: 'numeric', month: 'short' })}`}</p>}
    </>
  )
}

function RunNote({ hunt, running }) {
  const r = hunt.last_run
  if (running) return <p className="runnote">Checking job sources against your rules…</p>
  if (!r) return null
  const down = r.sources.filter((s) => s.status === 'failed').map((s) => s.name)
  const when = new Date(hunt.last_run_at).toLocaleString(undefined, { day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' })
  return (
    <details className="runnote">
      <summary>{r.added ? `Added ${r.added} ${r.added === 1 ? 'job' : 'jobs'} to To do` : 'No new matches'} after checking {r.checked} on {when}.{r.held > 0 && ` ${r.held} more are waiting because of your daily limit.`}{down.length > 0 && ` ${down.join(' and ')} could not be reached.`}</summary>
      {r.skipped.length > 0 && <><p>Jobs left out:</p><ul>{r.skipped.map(([why, n]) => <li key={why}><b>{n}</b> {why}</li>)}</ul></>}
      <p>{DEMO ? 'The full app checks real job sources every 6 hours.' : hunt.autopilot ? 'JobPath looks again every 6 hours.' : 'Automatic search is off. Turn it on in My profile, under Job rules.'}</p>
    </details>
  )
}
