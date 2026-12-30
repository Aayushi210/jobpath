import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { DEMO, api, downloadResume } from '../api'
import { RoleList, SkillPicker, useCatalog, useSuggestions } from '../components/Skills'

const STEPS = [['skills', 'Skills'], ['roles', 'Roles'], ['resume', 'Resume'], ['answers', 'Questions'], ['rules', 'Job rules']]
const NOTICE = ['Can join immediately', '15 days or less', '30 days', '60 days', '90 days', 'More than 90 days']

export default function Setup({ hunt, setHunt, email, onDeleted }) {
  const first = hunt.setup_done ? 'skills' : hunt.need[0] || 'rules'
  const [step, setStep] = useState(first)
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)
  const navigate = useNavigate()
  const index = STEPS.findIndex(([k]) => k === step)
  const go = (s) => { setMessage(''); setStep(s); window.scrollTo(0, 0) }

  async function save(body, { finish } = {}) {
    setBusy(true); setMessage('')
    try {
      const h = await api('/hunt', { method: 'PUT', body: finish ? { ...body, setup_done: true } : body })
      setHunt(h)
      if (finish) navigate('/app', { state: { run: true } })
      else if (hunt.setup_done) setMessage('Saved')
      else go(STEPS[index + 1][0])
    } catch (e) { setMessage(e.message) } finally { setBusy(false) }
  }

  const props = { hunt, setHunt, save, busy, next: () => go(STEPS[index + 1][0]) }
  return (
    <main className="setup">
      <nav className="steps" aria-label="Profile steps">
        <ol>
          {STEPS.map(([k, label]) => (
            <li key={k}>
              <button className={k === step ? 'on' : ''} aria-current={k === step ? 'step' : undefined} onClick={() => go(k)}>
                <span>{label}</span>
                {k !== 'rules' && !hunt.need.includes(k) && <span className="ok">Done</span>}
              </button>
            </li>
          ))}
        </ol>
      </nav>
      <div className="stepbody">
        {step === 'skills' && <SkillStep {...props} />}
        {step === 'roles' && <RoleStep {...props} />}
        {step === 'resume' && <ResumeStep {...props} />}
        {step === 'answers' && <AnswerStep {...props} email={email} />}
        {step === 'rules' && <RuleStep {...props} />}
        {message && <p className={message === 'Saved' ? 'saved' : 'error'} role="status">{message}</p>}
        {hunt.setup_done && step === 'skills' && <DeleteAccount onDeleted={onDeleted} />}
      </div>
    </main>
  )
}

const SaveButton = ({ hunt, busy, disabled }) => <button className="btn" disabled={busy || disabled}>{busy ? 'Saving…' : hunt.setup_done ? 'Save' : 'Save and continue'}</button>

function SkillStep({ hunt, save, busy }) {
  const [skills, setSkills] = useState(hunt.skills)
  return (
    <form onSubmit={(e) => { e.preventDefault(); save({ skills }) }}>
      <h1>What are your skills?</h1>
      <p>Add everything you could talk about in an interview. Years are optional, but employers often ask for them.</p>
      <SkillPicker skills={skills} onChange={setSkills} years />
      <SaveButton hunt={hunt} busy={busy} disabled={!skills.length} />
    </form>
  )
}

function RoleStep({ hunt, save, busy }) {
  const [roles, setRoles] = useState(hunt.roles)
  const [own, setOwn] = useState('')
  const suggestions = useSuggestions(hunt.skills)
  const toggle = (t) => setRoles((r) => (r.includes(t) ? r.filter((x) => x !== t) : [...r, t]))
  const others = roles.filter((r) => !suggestions.some((s) => s.title === r))
  const add = () => { if (own.trim() && !roles.includes(own.trim())) setRoles([...roles, own.trim()]); setOwn('') }
  return (
    <form onSubmit={(e) => { e.preventDefault(); save({ roles }) }}>
      <h1>Which roles should we look for?</h1>
      <p>{suggestions.length ? 'These suit your skills best. Pick up to 8.' : 'Type the job titles you want.'}</p>
      <RoleList suggestions={suggestions} picked={roles} onToggle={toggle} />
      {others.length > 0 && <ul className="chips">{others.map((r) => <li className="skill" key={r}><span>{r}</span><button type="button" aria-label={`Remove ${r}`} onClick={() => toggle(r)}>×</button></li>)}</ul>}
      <div className="inline">
        <label>Another job title<input value={own} onChange={(e) => setOwn(e.target.value)} onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); add() } }} maxLength={80} /></label>
        <button type="button" className="btn plain" onClick={add}>Add</button>
      </div>
      {roles.length > 8 && <p className="error">Pick 8 or fewer. You have {roles.length}.</p>}
      <SaveButton hunt={hunt} busy={busy} disabled={!roles.length || roles.length > 8} />
    </form>
  )
}

function ResumeStep({ hunt, setHunt, next }) {
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [found, setFound] = useState(null)

  async function store(call) {
    setBusy(true); setError('')
    try {
      const r = await call()
      const have = new Set(hunt.skills.map((s) => s.name))
      setFound({ skills: r.found.skills.filter((s) => !have.has(s)), pick: [] })
      // Fill only the blanks: anything the person typed stays as it is.
      setHunt(await api('/hunt', { method: 'PUT', body: { answers: { ...r.found.answers, ...hunt.answers } } }))
      setText('')
    } catch (e) { setError(e.message) } finally { setBusy(false) }
  }
  const upload = (file) => { if (!file) return; const f = new FormData(); f.append('file', file); store(() => api('/resume', { method: 'POST', body: f })) }

  async function addSkills() {
    setHunt(await api('/hunt', { method: 'PUT', body: { skills: [...hunt.skills, ...found.pick.map((name) => ({ name, years: null }))] } }))
    setFound({ skills: found.skills.filter((s) => !found.pick.includes(s)), pick: [] })
  }

  return (
    <div>
      <h1>Add your resume</h1>
      <p>{DEMO ? 'The demo keeps it in this browser only. It reads text files and pasted text, but not the contents of PDF or Word files.' : 'It is saved to your account so you can download it for each application, and used to fill in the next step.'}</p>
      {hunt.resume && (
        <div className="filebar">
          <div><b>{hunt.resume.filename}</b><small>Saved {new Date(hunt.resume.updated_at).toLocaleDateString(undefined, { day: 'numeric', month: 'long', year: 'numeric' })}</small></div>
          <button className="btn plain" onClick={() => downloadResume(hunt.resume.filename).catch((e) => setError(e.message))}>Download</button>
        </div>
      )}
      <label className="drop" onDragOver={(e) => e.preventDefault()} onDrop={(e) => { e.preventDefault(); upload(e.dataTransfer.files[0]) }}>
        <input type="file" accept=".pdf,.docx,.txt" disabled={busy} onChange={(e) => { upload(e.target.files[0]); e.target.value = '' }} />
        <b>{busy ? 'Reading your resume…' : hunt.resume ? 'Replace it with another file' : 'Choose a file or drop it here'}</b>
        <small>PDF, Word (.docx) or text, up to {DEMO ? 2 : 5} MB</small>
      </label>
      <details>
        <summary>Paste the text instead</summary>
        <label>Resume text<textarea rows="8" value={text} onChange={(e) => setText(e.target.value)} /></label>
        <button className="btn plain" disabled={busy || text.trim().length < 80} onClick={() => store(() => api('/resume/text', { method: 'PUT', body: { text } }))}>Save text</button>
      </details>
      {error && <p className="error" role="alert">{error}</p>}
      {found?.skills.length > 0 && (
        <div className="panel">
          <h2>Also in your resume</h2>
          <p>Pick the ones to add to your skills.</p>
          <div className="chips">
            {found.skills.map((s) => <button type="button" key={s} aria-pressed={found.pick.includes(s)} className={found.pick.includes(s) ? 'choice on' : 'choice'} onClick={() => setFound({ ...found, pick: found.pick.includes(s) ? found.pick.filter((x) => x !== s) : [...found.pick, s] })}>{s}</button>)}
          </div>
          <button className="btn plain" disabled={!found.pick.length} onClick={() => addSkills().catch((e) => setError(e.message))}>Add to my skills</button>
        </div>
      )}
      {!hunt.setup_done && <button className="btn" disabled={!hunt.resume || busy} onClick={next}>Continue</button>}
    </div>
  )
}

function AnswerStep({ hunt, save, busy, email }) {
  const catalog = useCatalog()
  const [a, setA] = useState({ name: hunt.name, ...hunt.answers })
  const set = (k) => (e) => setA({ ...a, [k]: e.target.value })
  if (!catalog) return <p className="muted">Loading…</p>
  return (
    <form onSubmit={(e) => { e.preventDefault(); save({ answers: a }) }}>
      <h1>Answer these once</h1>
      <p>Most application forms ask the same questions. Your answers will be ready to copy for every job.{!DEMO && ` Emails will show ${email}.`}</p>
      <div className="fields">
        <label>Full name<input required value={a.name || ''} onChange={set('name')} autoComplete="name" /></label>
        {catalog.questions.map((q) => (
          <label key={q.key} className={['proof', 'reason'].includes(q.key) ? 'wide' : ''}>
            <span>{q.label}{!q.required && <small> (optional)</small>}</span>
            {q.key === 'notice' ? <Select value={a.notice} onChange={set('notice')} options={NOTICE} />
              : ['relocate', 'authorised'].includes(q.key) ? <Select value={a[q.key]} onChange={set(q.key)} options={q.key === 'relocate' ? ['Yes', 'No', 'Depends on the city'] : ['Yes', 'No']} />
              : ['proof', 'reason'].includes(q.key) ? <textarea rows="3" value={a[q.key] || ''} onChange={set(q.key)} />
              : <input required={q.required} value={a[q.key] || ''} onChange={set(q.key)} type={q.key === 'experience' ? 'number' : 'text'} step="0.1" min="0" max="50" placeholder={{ expected_pay: '15 to 18 LPA', current_pay: '10 LPA' }[q.key]} />}
          </label>
        ))}
      </div>
      <p className="muted">Don’t enter Aadhaar, PAN, passport or bank details. No employer needs them to consider you.</p>
      <SaveButton hunt={hunt} busy={busy} />
    </form>
  )
}

const Select = ({ options, value, ...rest }) => (
  <select required value={value || ''} {...rest}><option value="" disabled>Choose</option>{options.map((o) => <option key={o}>{o}</option>)}</select>
)

function RuleStep({ hunt, save, busy }) {
  const catalog = useCatalog()
  const [r, setR] = useState({ ...hunt.rules, cities: (hunt.rules.cities || []).join(', '), exclude: (hunt.rules.exclude || []).join(', ') })
  const [auto, setAuto] = useState(hunt.setup_done ? hunt.autopilot : true)
  const india = r.country === 'India'
  const unit = india ? 100000 : 1
  const [pay, setPay] = useState(r.min_salary ? r.min_salary / unit : '')
  const mode = (m) => setR({ ...r, modes: r.modes.includes(m) ? r.modes.filter((x) => x !== m) : [...r.modes, m] })
  const list = (s) => s.split(',').map((x) => x.trim()).filter(Boolean)
  const currency = catalog?.countries[r.country] || ''

  function submit(e) {
    e.preventDefault()
    const rules = { ...r, cities: list(r.cities), exclude: list(r.exclude), min_salary: pay === '' ? null : Number(pay) * unit, max_years: r.max_years === '' ? null : r.max_years, per_day: Number(r.per_day), min_score: Number(r.min_score), max_age_hours: Number(r.max_age_hours || 24) }
    save({ rules, autopilot: auto }, { finish: !hunt.setup_done })
  }
  return (
    <form onSubmit={submit}>
      <h1>Which jobs should land in To do?</h1>
      <p>Only jobs that pass every rule are added.</p>
      <div className="fields">
        <label>Country you want to work from<select value={r.country} onChange={(e) => { setPay(''); setR({ ...r, country: e.target.value }) }}>{Object.keys(catalog?.countries || { [r.country]: 1 }).map((c) => <option key={c}>{c}</option>)}</select></label>
        <fieldset><legend>Work type</legend>
          <label className="check"><input type="checkbox" checked={r.modes.includes('remote')} onChange={() => mode('remote')} />Remote</label>
          <label className="check"><input type="checkbox" checked={r.modes.includes('onsite')} onChange={() => mode('onsite')} />Office or hybrid</label>
        </fieldset>
        {r.modes.includes('onsite') && <label>Cities, separated by commas<input value={r.cities} onChange={(e) => setR({ ...r, cities: e.target.value })} placeholder={india ? 'Pune, Bengaluru' : ''} /></label>}
        {r.modes.includes('onsite') && <label className="check end"><input type="checkbox" checked={r.anywhere} onChange={(e) => setR({ ...r, anywhere: e.target.checked })} />Any city in {r.country} is fine</label>}
        <label>{india ? 'Lowest yearly pay, in ₹ lakh' : `Lowest yearly pay, in ${currency}`}<input type="number" min="0" step={india ? '0.5' : '1000'} value={pay} onChange={(e) => setPay(e.target.value)} /></label>
        <label>Skip jobs asking for more than this many years<input type="number" min="0" max="50" value={r.max_years ?? ''} onChange={(e) => setR({ ...r, max_years: e.target.value })} /></label>
        <label>Only jobs posted in the last<select value={r.max_age_hours || 24} onChange={(e) => setR({ ...r, max_age_hours: e.target.value })}><option value="24">24 hours</option><option value="72">3 days</option><option value="168">7 days</option></select></label>
        <label>How close the match should be<select value={r.min_score} onChange={(e) => setR({ ...r, min_score: e.target.value })}><option value="35">Loose, more jobs</option><option value="50">Balanced</option><option value="70">Close, fewer jobs</option></select></label>
        <label>Most new jobs per day<input type="number" min="1" max="50" required value={r.per_day} onChange={(e) => setR({ ...r, per_day: e.target.value })} /></label>
        <label className="wide">Companies or words to skip, separated by commas<input value={r.exclude} onChange={(e) => setR({ ...r, exclude: e.target.value })} placeholder="Your current employer, internship" /></label>
      </div>
      {!DEMO && <label className="check"><input type="checkbox" checked={auto} onChange={(e) => setAuto(e.target.checked)} />Look for new jobs every 6 hours</label>}
      <p className="muted">JobPath prepares applications but never sends them. Jobs that don’t state pay or experience are kept and marked, so you can decide.</p>
      <button className="btn" disabled={busy || !r.modes.length}>{busy ? 'Saving…' : hunt.setup_done ? 'Save' : DEMO ? 'Save and see sample jobs' : 'Save and find jobs'}</button>
    </form>
  )
}

function DeleteAccount({ onDeleted }) {
  const [sure, setSure] = useState(false)
  const [error, setError] = useState('')
  return (
    <div className="danger">
      {sure ? (
        <><p>This removes your resume, answers and board {DEMO ? 'from this browser' : 'for good'}.</p>
          <button className="btn red" onClick={() => api('/me', { method: 'DELETE' }).then(onDeleted).catch((e) => setError(e.message))}>{DEMO ? 'Delete my demo data' : 'Delete my account'}</button>{' '}
          <button className="btn plain" onClick={() => setSure(false)}>Keep it</button>{error && <p className="error">{error}</p>}</>
      ) : <button className="link quiet" onClick={() => setSure(true)}>{DEMO ? 'Delete my demo data' : 'Delete my account'}</button>}
    </div>
  )
}
