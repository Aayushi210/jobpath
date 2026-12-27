import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'

const EVIDENCE = { shown: 'Shown in your work', project: 'Mini project done', listed: 'Listed only', related: 'Related skill', missing: 'Missing' }
const KIND = { learn: 'Learn', project: 'Mini project', resume: 'Resume', practice: 'Practice' }
const day = (iso) => new Date(`${iso}T00:00`).toLocaleDateString(undefined, { day: 'numeric', month: 'short' })

export default function Career({ hunt, setHunt }) {
  const [data, setData] = useState(null)
  const [editing, setEditing] = useState(false)
  const [error, setError] = useState('')
  useEffect(() => { api('/career').then(setData).catch((e) => setError(e.message)) }, [])

  if (!data) return <main className="page"><p className={error ? 'error' : 'muted'}>{error || 'Loading…'}</p></main>
  if (!data.plan || editing) {
    return <PlanForm data={data} hunt={hunt} setHunt={setHunt} onCancel={data.plan ? () => setEditing(false) : null}
      onDone={(d) => { setData(d); setEditing(false); window.scrollTo(0, 0) }} onResume={(resume) => setData({ ...data, resume })} />
  }
  return <Plan data={data} setData={setData} onEdit={() => { setEditing(true); window.scrollTo(0, 0) }} />
}

function PlanForm({ data, hunt, setHunt, onDone, onCancel, onResume }) {
  const p = data.plan
  const firstRole = p?.role || hunt.roles.find((r) => data.roles.includes(r)) || ''
  const [role, setRole] = useState(firstRole)
  const [level, setLevel] = useState(p?.level || 'entry')
  const [hours, setHours] = useState(p?.hours || 8)
  const [weeks, setWeeks] = useState(p?.length || 8)
  const [jd, setJd] = useState('')
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')

  async function upload(file) {
    if (!file) return
    setBusy('resume'); setError('')
    try {
      const body = new FormData()
      body.append('file', file)
      const r = await api('/resume', { method: 'POST', body })
      onResume(r.filename)
      setHunt(await api('/hunt'))
    } catch (e) { setError(e.message) } finally { setBusy('') }
  }
  async function submit(e) {
    e.preventDefault()
    setBusy('plan'); setError('')
    try { onDone(await api('/career', { method: 'POST', body: { role, level, hours: Number(hours), weeks: Number(weeks), job_description: jd } })) }
    catch (err) { setError(err.message) } finally { setBusy('') }
  }

  return (
    <main className="page">
      <h1>{p ? 'Change your career plan' : 'Plan your next role'}</h1>
      <p>Upload your resume and choose the job you want. You get a score, the skills to work on, and a plan for each week with free lessons and mini projects.</p>
      <form className="panel" onSubmit={submit}>
        {data.resume && <div className="filebar"><div><b>{data.resume}</b><small>This resume will be used</small></div></div>}
        <label className="drop" onDragOver={(e) => e.preventDefault()} onDrop={(e) => { e.preventDefault(); upload(e.dataTransfer.files[0]) }}>
          <input type="file" accept=".pdf,.docx,.txt" disabled={!!busy} onChange={(e) => { upload(e.target.files[0]); e.target.value = '' }} />
          <b>{busy === 'resume' ? 'Reading your resume…' : data.resume ? 'Use a newer resume' : 'Choose your resume or drop it here'}</b>
          <small>PDF, Word (.docx) or text, up to 5 MB</small>
        </label>
        <div className="fields">
          <label>Target role
            <input list="career-roles" value={role} onChange={(e) => setRole(e.target.value)} required minLength={2} maxLength={80} placeholder="Type or choose a role" />
            <datalist id="career-roles">{data.roles.map((r) => <option key={r} value={r} />)}</datalist>
          </label>
          <label>Level you are aiming for
            <select value={level} onChange={(e) => setLevel(e.target.value)}>{data.levels.map((l) => <option key={l.id} value={l.id}>{l.label}</option>)}</select>
          </label>
          <label>Study hours each week<input type="number" min="3" max="40" value={hours} onChange={(e) => setHours(e.target.value)} required /></label>
          <label>Time until you want to be ready
            <select value={weeks} onChange={(e) => setWeeks(e.target.value)}>{[4, 8, 12, 16].map((w) => <option key={w} value={w}>{w} weeks</option>)}</select>
          </label>
        </div>
        <details>
          <summary>Aim at one specific job instead</summary>
          <label>Paste the job description<textarea rows="6" maxLength={20000} value={jd} onChange={(e) => setJd(e.target.value)} /></label>
        </details>
        {p && <p className="muted">Finished mini projects still count after you change the plan.</p>}
        {error && <p className="error" role="alert">{error}</p>}
        <div className="inline">
          <button className="btn" disabled={!!busy || !data.resume}>{busy === 'plan' ? 'Making your plan…' : 'Score my resume and make a plan'}</button>
          {onCancel && <button type="button" className="link" onClick={onCancel}>Keep my current plan</button>}
        </div>
      </form>
    </main>
  )
}

function Plan({ data, setData, onEdit }) {
  const { analysis: a, plan: p } = data
  const [error, setError] = useState('')
  const [saving, setSaving] = useState('')
  const isDone = (w) => w.tasks.every((t) => t.done)
  const current = p.weeks.find((w) => !isDone(w))?.n
  const gain = a.score - p.start_score

  async function toggle(t) {
    setError(''); setSaving(t.id)
    try { setData(await api(`/career/tasks/${encodeURIComponent(t.id)}?done=${!t.done}`, { method: 'PUT' })) }
    catch (e) { setError(e.message) } finally { setSaving('') }
  }

  return (
    <main className="page career">
      <div className="between wrap"><h1>Your plan: {p.role}</h1><button className="btn plain" onClick={onEdit}>Change plan or resume</button></div>

      <section className="panel scorebox" aria-label="Your score">
        <div className="bigscore"><strong>{a.score}</strong><span>out of 100</span>{gain !== 0 && <b className={gain > 0 ? 'fresh' : 'due'}>{gain > 0 ? `Up ${gain}` : `Down ${-gain}`} since you started</b>}</div>
        <dl className="parts">
          {a.parts.map((x) => <div key={x.id}><dt>{x.label}</dt><dd><progress max={x.max} value={x.points} aria-label={x.label} /><span>{x.points}/{x.max}</span></dd></div>)}
        </dl>
        <p className="muted">An estimate of how well your resume shows what this role asks for{p.from_job ? ', based on the job you pasted' : ''}. It does not predict whether you will be hired.</p>
        <ShareLine nickname={p.nickname} score={a.score} />
      </section>

      <section className="panel">
        <h2>Must-have skills</h2>
        <SkillRows rows={a.core} />
        {a.extra.length > 0 && <><h2>Extra skills</h2><SkillRows rows={a.extra} /></>}
        <p className="muted">A skill counts fully when your resume shows it in a line about work you did. Naming it in a list counts for a little over half.</p>
      </section>

      <section className="panel">
        <h2>Resume check</h2>
        <ul className="checks">{a.checks.map((c) => <li key={c.id} className={c.ok ? 'ok' : 'no'}><b>{c.label}</b><span>{c.ok ? 'Good' : c.tip}</span></li>)}</ul>
        <Review available={data.ai} />
      </section>

      <section className="weeks">
        <div className="between wrap"><h2>Week by week</h2><span className="muted">{p.weeks_done} of {p.weeks.length} weeks done, up to {p.hours} hours a week</span></div>
        {p.over && <p className="notice">This needs {p.weeks.length} weeks at {p.hours} hours a week, more than the {p.length} you chose. Add hours to finish sooner.</p>}
        {p.weeks.length < p.length && <p className="muted">You asked for up to {p.length} weeks. {p.weeks.length} {p.weeks.length === 1 ? 'is' : 'are'} enough for the skills that raise your score most.</p>}
        {error && <p className="error" role="alert">{error}</p>}
        {p.weeks.map((w) => <Week key={w.n} w={w} state={isDone(w) ? 'done' : w.n === current ? 'doing' : 'todo'} toggle={toggle} saving={saving} />)}
        {p.later.length > 0 && <div className="panel"><h3>Left for later</h3><p>These did not fit in the time you chose: {p.later.map((x) => `${x.skill} (about ${x.hours} hours)`).join(', ')}.</p></div>}
      </section>
    </main>
  )
}

function SkillRows({ rows }) {
  return (
    <ul className="skillrows">
      {rows.map((r) => <li key={r.skill}><b>{r.skill}</b><span className={`tag ${r.level}`}>{EVIDENCE[r.level]}</span><small>{r.level === 'missing' ? '' : r.why}</small></li>)}
    </ul>
  )
}

function Week({ w, state, toggle, saving }) {
  const [open, setOpen] = useState(state === 'doing')
  useEffect(() => { if (state === 'doing') setOpen(true) }, [state])
  const sources = []
  w.tasks.forEach((t) => t.kind === 'learn' && t.resources.forEach((r) => { if (!sources.some((s) => s.url === r.url)) sources.push(r) }))
  return (
    <article className={`week ${state}`}>
      <button className="weekhead" aria-expanded={open} onClick={() => setOpen(!open)}>
        <span className="weekno">Week {w.n}</span>
        <span className="weektitle"><b>{w.title}</b><small>{day(w.starts)} to {day(w.ends)}, {w.hours} hours</small></span>
        <span className="weekstate">{state === 'done' ? 'Done' : `${w.tasks.filter((t) => t.done).length}/${w.tasks.length}`}</span>
      </button>
      {open && (
        <div className="weekbody">
          <ul className="guide">
            {w.tasks.map((t) => (
              <li key={t.id} className={t.done ? 'done' : ''}>
                <div className="guiderow">
                  <input type="checkbox" id={`t-${t.id}`} checked={t.done} disabled={saving === t.id} onChange={() => toggle(t)} />
                  <label htmlFor={`t-${t.id}`}>{t.title}</label>
                  <small>{KIND[t.kind]}, {t.hours} h</small>
                </div>
                {(t.detail || t.skill) && <p className="taskdetail">{t.kind === 'learn' && !t.detail ? t.skill : t.detail}</p>}
              </li>
            ))}
          </ul>
          {sources.length > 0 && <div className="learnfrom"><h3>Where to learn, free</h3><ul>{sources.map((s) => <li key={s.url}><a href={s.url} target="_blank" rel="noreferrer">{s.title}</a></li>)}</ul></div>}
        </div>
      )}
    </article>
  )
}

function ShareLine({ nickname, score }) {
  if (nickname) return <p>You share this score as <b>{nickname}</b>. <Link to="/app/community">Open the community board</Link></p>
  return <p>Your score of {score} is private. <Link to="/app/community">Share it on the community board</Link> under a nickname if you like.</p>
}

function Review({ available }) {
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  if (!available) return null
  async function run() {
    setBusy(true); setError('')
    try { setText((await api('/career/review', { method: 'POST' })).result) } catch (e) { setError(e.message) } finally { setBusy(false) }
  }
  return (
    <div className="stack">
      <h3>Written review by AI</h3>
      <p>Get your strongest points, main gaps and rewritten resume lines. Your resume text is sent to Anthropic’s Claude to write it.</p>
      <button className="btn plain" disabled={busy} onClick={run}>{busy ? 'Reviewing…' : text ? 'Review again' : 'Review my resume'}</button>
      {error && <p className="error" role="alert">{error}</p>}
      {text && <pre className="result">{text}</pre>}
    </div>
  )
}
