import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, downloadResume } from '../api'
import Modal from './Modal'

export const OUTCOMES = { applied: 'Waiting to hear', screening: 'Screening', interview: 'Interview', offer: 'Offer', rejected: 'Rejected', withdrawn: 'Withdrawn' }

export function Copy({ text, label = 'Copy', what }) {
  const [state, setState] = useState('')
  async function go() {
    try { await navigator.clipboard.writeText(text); setState('Copied') } catch { setState('Select and copy') }
    setTimeout(() => setState(''), 1500)
  }
  return <button type="button" className="link" aria-label={what ? `Copy ${what}` : undefined} onClick={go}>{state || label}</button>
}

const money = (v, cur) => new Intl.NumberFormat(cur === 'INR' ? 'en-IN' : undefined, { style: 'currency', currency: cur, maximumFractionDigits: 0 }).format(v)

export default function JobPanel({ id, hunt, onClose, onChange, onRemoved }) {
  const [a, setA] = useState(null)
  const [letter, setLetter] = useState('')
  const [notes, setNotes] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState('')
  const [tips, setTips] = useState('')

  useEffect(() => { api(`/applications/${id}`).then((d) => { setA(d); setLetter(d.cover_letter); setNotes(d.notes) }).catch((e) => setError(e.message)) }, [id])

  async function patch(body) {
    setError('')
    try { const d = await api(`/applications/${id}`, { method: 'PATCH', body }); setA((x) => ({ ...x, ...d })); onChange(d); return true }
    catch (e) { setError(e.message); return false }
  }
  // Unsaved text is kept when the panel closes, so nothing typed is lost.
  async function close() {
    const body = {}
    if (a && letter !== a.cover_letter) body.cover_letter = letter
    if (a && notes !== a.notes) body.notes = notes
    if (!Object.keys(body).length || await patch(body)) onClose()
  }
  async function busyRun(name, fn) { setBusy(name); setError(''); try { await fn() } catch (e) { setError(e.message) } finally { setBusy('') } }

  if (!a) return <Modal className="side" label="Job" onClose={onClose}>{error ? <p className="error">{error}</p> : <p className="muted">Loading…</p>}</Modal>

  const m = a.match
  const finished = a.status in OUTCOMES
  const blanks = a.answers.filter((x) => !x.a).length
  const openLink = (text, cls, after) => <a className={cls} href={a.url} target="_blank" rel="noopener noreferrer" onClick={after}>{text}</a>
  return (
    <Modal className="side" label={`${a.role} at ${a.company}`} onClose={close}>
      <header className="jobhead">
        <h2>{a.role}</h2>
        <p>{a.company}{a.location && `, ${a.location}`}</p>
        {m?.currency && (m.salary_max || m.salary_min) && <p>{money(m.salary_min || m.salary_max, m.currency)}{m.salary_min && m.salary_max && m.salary_max !== m.salary_min ? ` to ${money(m.salary_max, m.currency)}` : ''} a year</p>}
        {a.source !== 'You' && a.url && <p className="muted">Listed on {openLink(a.source, '')}</p>}
      </header>

      <div className={`action ${finished ? 'done' : a.status === 'applying' ? 'doing' : 'todo'}`}>
        {a.status === 'saved' && <>
          <p>Your application is ready. Opening the job page moves this card to In progress.</p>
          {a.url ? openLink('Open job page and start', 'btn', () => patch({ status: 'applying' })) : <button className="btn" onClick={() => patch({ status: 'applying' })}>Start this application</button>}
        </>}
        {a.status === 'applying' && <>
          <p>Fill in the employer’s form with the letter and answers below, then submit it on their page.</p>
          <div className="inline">
            <button className="btn" onClick={() => patch({ status: 'applied' })}>I submitted it</button>
            {a.url && openLink('Open job page', 'btn plain')}
            <button className="link" onClick={() => patch({ status: 'saved' })}>Move back to To do</button>
          </div>
        </>}
        {finished && <div className="fields">
          <label>Result so far<select value={a.status} onChange={(e) => patch({ status: e.target.value })}>{Object.entries(OUTCOMES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>
          <label>Follow up on<input type="date" value={a.follow_up || ''} onChange={(e) => patch({ follow_up: e.target.value || null })} /></label>
          <button className="link" onClick={() => patch({ status: 'applying' })}>Not submitted yet? Move back to In progress</button>
        </div>}
      </div>
      {error && <p className="error" role="alert">{error}</p>}

      {m && (m.matched.length > 0 || m.missing.length > 0) && <section>
        <h3>Skills in the job description</h3>
        <ul className="chips">{m.matched.map((s) => <li key={s} className="have">✓ {s}</li>)}{m.missing.map((s) => <li key={s} className="lack">{s}</li>)}</ul>
        <p className="muted">{m.missing.length ? 'Unticked skills are not in your profile. Be ready to talk about them.' : 'You have every skill we found in this description.'}</p>
      </section>}
      {m?.notes?.length > 0 && <p className="notice">{m.notes.join('. ')}. Check the job page.</p>}

      <section>
        <h3>Resume</h3>
        <div className="inline">
          {hunt.resume && <button className="btn plain" onClick={() => downloadResume(hunt.resume.filename).catch((e) => setError(e.message))}>Download {hunt.resume.filename}</button>}
          {hunt.ai && a.description && <button className="btn plain" disabled={!!busy} onClick={() => busyRun('tips', async () => { const { text } = await api('/resume'); setTips((await api('/ai', { method: 'POST', body: { task: 'tailor_resume', resume: text.slice(0, 20000), job_description: a.description } })).result) })}>{busy === 'tips' ? 'Comparing…' : 'Suggest resume changes for this job'}</button>}
        </div>
        {tips && <pre className="result">{tips}</pre>}
      </section>

      <section>
        <div className="between"><h3>Cover letter</h3><Copy text={letter} what="cover letter" /></div>
        <label><span className="sr">Cover letter</span><textarea rows="13" maxLength={10000} value={letter} onChange={(e) => setLetter(e.target.value)} /></label>
        <div className="inline">
          {letter !== a.cover_letter && <button className="btn plain" onClick={() => patch({ cover_letter: letter })}>Save letter</button>}
          {hunt.ai && a.description && <button className="btn plain" disabled={!!busy} onClick={() => busyRun('letter', async () => { const d = await api(`/applications/${id}/letter`, { method: 'POST' }); setA((x) => ({ ...x, ...d })); setLetter(d.cover_letter) })}>{busy === 'letter' ? 'Writing…' : 'Rewrite with AI'}</button>}
          <span className="muted">{{ basic: 'Built from your profile. Add a line about why you want this job.', ai: 'Written by AI from your resume. Check every fact before you send it.', you: 'Edited by you.' }[a.letter_by]}</span>
        </div>
      </section>

      <section>
        <h3>Your answers</h3>
        {blanks > 0 && <p className="muted">{blanks} {blanks === 1 ? 'answer is' : 'answers are'} blank. <Link to="/app/setup">Fill in your profile</Link></p>}
        <dl className="answers">{a.answers.map((x) => <div key={x.q}><dt>{x.q}</dt><dd>{x.a || <span className="muted">Blank</span>}</dd>{x.a && <Copy text={x.a} what={x.q} />}</div>)}</dl>
      </section>

      {a.description && <details><summary>Job description</summary><pre className="result">{a.description}</pre></details>}
      <section><label>Notes<textarea rows="3" maxLength={5000} value={notes} onChange={(e) => setNotes(e.target.value)} onBlur={() => notes !== a.notes && patch({ notes })} /></label></section>
      <button className="link red" onClick={() => busyRun('remove', async () => { await api(`/applications/${id}`, { method: 'DELETE' }); onRemoved(id) })}>Remove this job</button>
    </Modal>
  )
}
