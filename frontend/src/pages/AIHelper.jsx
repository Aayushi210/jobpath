import { useEffect, useState } from 'react'
import { api } from '../api'
import { Copy } from '../components/JobPanel'

const TASKS = [
  ['tailor_resume', 'Tailor resume + match score', true, true],
  ['cover_letter', 'Cover letter', true, true],
  ['interview_questions', 'Interview questions', true, true],
  ['referral_message', 'Referral message', true, true],
  ['answer_review', 'Review my interview answer', true, false],
]

export default function AIHelper({ hunt }) {
  const [task, setTask] = useState('tailor_resume')
  const [resume, setResume] = useState('')
  const [jd, setJd] = useState('')
  const [extra, setExtra] = useState('')
  const [result, setResult] = useState('')
  const [remaining, setRemaining] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  useEffect(() => { api('/resume').then((r) => setResume(r.text.slice(0, 20000))).catch(() => {}) }, [])
  const needsJd = task !== 'answer_review'

  async function run(e) {
    e.preventDefault()
    setError(''); setResult(''); setBusy(true)
    try {
      const r = await api('/ai', { method: 'POST', body: { task, resume, job_description: jd, extra } })
      setResult(r.result); setRemaining(r.remaining_today)
    } catch (err) { setError(err.message) } finally { setBusy(false) }
  }

  return (
    <main className="page">
      <h1>Writing help</h1>
      <p className="muted">AI drafts from your saved resume. Check every fact before you send anything.</p>
      {!hunt.ai && <p className="notice">AI writing is not switched on for this site yet. Your board still prepares basic cover letters.</p>}
      <form className="panel stack" onSubmit={run}>
        <div className="chips">{TASKS.map(([id, label]) => <button type="button" key={id} aria-pressed={task === id} className={`choice ${task === id ? 'on' : ''}`} onClick={() => setTask(id)}>{label}</button>)}</div>
        <label>Your resume <textarea rows="8" value={resume} onChange={(e) => setResume(e.target.value)} placeholder="Paste your resume text" /></label>
        {needsJd && <label>Job description<textarea rows="8" value={jd} onChange={(e) => setJd(e.target.value)} placeholder="Paste the job description" /></label>}
        {(task === 'answer_review' || task === 'referral_message') && (
          <label>{task === 'answer_review' ? 'Question and your draft answer' : 'Extra context (optional: person, company)'}
            <textarea rows="4" value={extra} onChange={(e) => setExtra(e.target.value)} />
          </label>
        )}
        <button className="btn" disabled={busy || !hunt.ai}>{busy ? 'Writing…' : 'Write it'}</button>
      </form>
      {error && <p className="error">{error}</p>}
      {result && (
        <div className="panel">
          <div className="between"><h2>Result</h2><Copy text={result} /></div>
          <pre className="result">{result}</pre>
          {remaining !== null && <p className="muted">{remaining} AI requests left today</p>}
        </div>
      )}
    </main>
  )
}
