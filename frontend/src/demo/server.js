// Stands in for the JobPath server on the public demo page. Everything is kept in this browser's storage and nothing is sent anywhere.
import D from './data.json'
import { answersFor, basicLetter, canonical, evaluate, findSkills, suggestRoles } from './matching'

const KEY = 'jobpath_demo'
const RULES = { country: 'India', modes: ['remote', 'onsite'], cities: [], anywhere: false, min_salary: null, max_years: null, min_score: 50, max_age_hours: 24, per_day: 15, exclude: [] }
const fresh = () => ({ name: '', email: 'you@example.com', skills: [], roles: [], answers: {}, rules: RULES, setup_done: false, resume: null, apps: [], next: 1, steps: [], last_run: null, last_run_at: null })
const FINISHED = ['applied', 'screening', 'interview', 'offer', 'rejected', 'withdrawn']

let memory = null // used when the browser blocks storage
function read() { try { return JSON.parse(localStorage.getItem(KEY)) || memory || fresh() } catch { return memory || fresh() } }
function write(s) {
  memory = s
  try { localStorage.setItem(KEY, JSON.stringify(s)) } catch { /* storage full or blocked: keep it for this visit */ }
}
const fail = (m) => { throw new Error(m) }
const now = () => new Date().toISOString()

function need(s) {
  return [!s.skills.length && 'skills', !s.roles.length && 'roles', !s.resume && 'resume',
    (!s.name || D.questions.some(([k, , , req]) => req && !s.answers[k])) && 'answers'].filter(Boolean)
}
const huntOut = (s) => ({
  name: s.name, skills: s.skills, roles: s.roles, answers: s.answers, rules: s.rules, autopilot: false, setup_done: s.setup_done, need: need(s),
  last_run: s.last_run, last_run_at: s.last_run_at, ai: false, resume: s.resume && { filename: s.resume.filename, updated_at: s.resume.updated_at, has_file: !!s.resume.file },
})

// Made-up listings built around the visitor's own roles, including some that should be left out so the rules can be seen working.
function sampleJobs(s) {
  const { rules } = s, place = rules.cities[0] || rules.country, currency = D.country[rules.country][0]
  const chosen = s.roles.slice(0, 4), others = D.roles.map((r) => r.title).filter((t) => !chosen.includes(t)).slice(0, 3)
  const jobs = []
  const add = (title, company, location, remote, hours, exp, skills, pay) => jobs.push({
    title, company, location, remote, posted_at: new Date(Date.now() - hours * 36e5).toISOString(), currency: pay ? currency : '', salary_min: pay || null, salary_max: pay ? pay * 1.25 : null,
    description: `This is a made-up listing for the JobPath demo.\n${company} is looking for a ${title}. ${exp} years of experience.\nYou will work with ${skills.join(', ')}.`,
  })
  chosen.forEach((title, i) => {
    const r = D.roles.find((x) => x.title === title), core = r?.core || s.skills.slice(0, 3).map((x) => x.name), plus = r?.plus || []
    const n = i * 3
    add(title, `Sample Company ${n + 1}`, place, false, 2 + i * 3, '2 to 4', [...core, ...plus.slice(0, 2)], rules.min_salary ? rules.min_salary * 1.1 : null)
    add(r?.titles[1] || title, `Sample Company ${n + 2}`, 'Anywhere', true, 5 + i * 4, '1 to 3', [...core, ...plus.slice(2, 4)])
    add(title, `Sample Company ${n + 3}`, place, false, 9 + i * 2, '10+', core)
    add(title, `Older Sample ${i + 1}`, 'Anywhere', true, 40, '2 to 4', core)
  })
  others.forEach((title, i) => add(title, `Other Sample ${i + 1}`, 'Anywhere', true, 6, '1 to 3', D.roles.find((r) => r.title === title).core))
  return jobs
}

function run(s) {
  const seen = new Set(s.apps.map((a) => a.company + a.role)), skipped = {}
  const fits = []
  let checked = 0
  const hours = s.rules.max_age_hours || 24
  for (const j of sampleJobs(s)) {
    if (seen.has(j.company + j.title)) continue
    checked++
    const old = (Date.now() - new Date(j.posted_at)) / 36e5 > hours
    const m = evaluate(j, s.skills, s.roles, s.rules), why = old ? `posted more than ${hours === 24 ? '24 hours' : `${hours / 24} days`} ago` : m.blocked
    if (why) skipped[why] = (skipped[why] || 0) + 1
    else fits.push([j, m])
  }
  fits.sort((a, b) => b[1].score - a[1].score)
  const take = fits.slice(0, s.rules.per_day)
  for (const [j, m] of take) addApp(s, { company: j.company, role: j.title, location: j.location, source: 'Sample', posted_at: j.posted_at, description: j.description, match: { ...m, salary_min: j.salary_min, salary_max: j.salary_max, currency: j.currency } })
  s.last_run_at = now()
  s.last_run = { checked, added: take.length, held: fits.length - take.length, skipped: Object.entries(skipped).sort((a, b) => b[1] - a[1]), sources: [] }
}

function addApp(s, a) {
  const app = { id: s.next++, status: 'saved', url: '', location: '', source: 'You', notes: '', description: '', match: null, follow_up: null, posted_at: null, applied_at: null, created_at: now(), ...a }
  app.cover_letter = basicLetter(s, s, app)
  app.letter_by = 'basic'
  s.apps.unshift(app)
  return app
}

function seed() {
  const s = fresh()
  Object.assign(s, {
    name: 'Sample User', roles: ['AI Engineer', 'Python Developer'], setup_done: true,
    skills: [['Python', 3], ['LLMs', 2], ['RAG', 2], ['LangChain', 1.5], ['Generative AI', 2], ['AWS', 2], ['FastAPI', 2], ['SQL', 3], ['REST APIs', 3]].map(([name, years]) => ({ name, years })),
    answers: { phone: '00000 00000', city: 'Pune', experience: '3', current_title: 'Software Engineer', education: 'B.Tech', notice: '30 days', expected_pay: '15 LPA', relocate: 'Yes', authorised: 'Yes' },
    rules: { ...RULES, cities: ['Pune', 'Bengaluru'], max_years: 5 },
    resume: { filename: 'Sample resume.txt', updated_at: now(), text: 'Sample User. Software Engineer with 3 years of experience in Python, FastAPI, LangChain, RAG and AWS. This is a made-up resume for the demo.' },
  })
  run(s)
  const [a, b, c] = s.apps
  a.status = 'applying'
  Object.assign(b, { status: 'interview', applied_at: now() })
  if (c) Object.assign(c, { status: 'applied', applied_at: now(), follow_up: new Date(Date.now() + 5 * 864e5).toLocaleDateString('en-CA') })
  return s
}

const plus = (s) => encodeURIComponent(s).replaceAll('%20', '+')
function links(p) {
  const role = p.get('role').trim(), remote = p.get('remote') === 'true', exp = p.get('experience_years'), city = (p.get('location') || '').trim()
  const loc = remote && !city ? 'Remote' : city, slug = (t) => t.toLowerCase().replaceAll('/', ' ').trim().split(/\s+/).join('-'), q = plus(role), l = plus(loc)
  return [
    ['LinkedIn', `https://www.linkedin.com/jobs/search/?keywords=${q}&location=${l}${remote ? '&f_WT=2' : ''}&sortBy=DD`],
    ['Naukri', `https://www.naukri.com/${encodeURIComponent(slug(role))}-jobs${loc && loc !== 'Remote' ? `-in-${encodeURIComponent(slug(loc))}` : ''}${exp ? `?experience=${plus(exp)}` : ''}`],
    ['Indeed India', `https://in.indeed.com/jobs?q=${q}&l=${l}&sort=date`],
    ['Foundit', `https://www.foundit.in/srp/results?query=${q}&locations=${l}`],
    ['Glassdoor', `https://www.glassdoor.co.in/Job/jobs.htm?sc.keyword=${q}&locKeyword=${l}`],
    ['Instahyre', `https://www.instahyre.com/search-jobs/?search=${q}`],
    ['Google Jobs', `https://www.google.com/search?q=${plus(`${role} jobs ${loc}`)}&ibp=htl;jobs`],
  ].map(([site, url]) => ({ site, url }))
}

function details(text) {
  const first = (r) => (text.match(r)?.[0] || '').trim().replace(/[.,/)]+$/, '')
  const answers = { phone: first(/(?<!\d)(?:\+\d{1,3}[ -]?)?\d{5}[ -]?\d{5}(?!\d)/), linkedin: first(/(?:https?:\/\/)?(?:www\.)?linkedin\.com\/in\/[\w%-]+/i), portfolio: first(/(?:https?:\/\/)?(?:www\.)?github\.com\/[\w-]+/i), experience: text.match(/(\d{1,2}(?:\.\d)?)\s*\+?\s*(?:years|yrs)/i)?.[1] || '' }
  return { skills: findSkills(text.replace(/\S+\.(?:com|in|io|org|net)\/\S*/g, ' ')), answers: Object.fromEntries(Object.entries(answers).filter(([, v]) => v)) }
}

const asDataUrl = (file) => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = () => no(new Error('This file could not be opened.')); r.readAsDataURL(file) })

export async function demoApi(path, { method = 'GET', body } = {}) {
  const url = new URL(path, 'http://demo'), route = `${method} ${url.pathname}`, s = read()
  const done = (out) => { write(s); return structuredClone(out) }

  if (route === 'POST /demo/seed') { const x = seed(); write(x); return null }
  if (route === 'GET /catalog') return { skills: Object.keys(D.skills).sort(), questions: D.questions.map(([key, label, , required]) => ({ key, label, required })), countries: Object.fromEntries(Object.entries(D.country).map(([c, v]) => [c, v[0]])) }
  if (route === 'POST /suggest') return { roles: suggestRoles(body.skills) }
  if (route === 'GET /me') return { id: 1, name: s.name, email: s.email }
  if (route === 'DELETE /me') { memory = null; try { localStorage.removeItem(KEY) } catch { /* blocked */ } return null }
  if (route === 'GET /hunt') return huntOut(s)
  if (route === 'PUT /hunt') {
    if (body.skills) { const m = new Map(); for (const x of body.skills) if (!m.has(canonical(x.name))) m.set(canonical(x.name), x.years ?? null); s.skills = [...m].map(([name, years]) => ({ name, years })) }
    if (body.roles) s.roles = [...new Set(body.roles.map((r) => r.trim().slice(0, 80)).filter(Boolean))]
    if (body.answers) {
      if ('name' in body.answers) s.name = body.answers.name.trim()
      s.answers = Object.fromEntries(D.questions.map(([k]) => [k, (body.answers[k] || '').trim()]).filter(([, v]) => v))
    }
    if (body.rules) s.rules = { ...body.rules, max_years: body.rules.max_years == null ? null : Number(body.rules.max_years) }
    if (body.setup_done) { const n = need(s); if (n.length) fail(`Finish these steps first: ${n.join(', ')}`); s.setup_done = true }
    return done(huntOut(s))
  }
  if (route === 'POST /hunt/run') { run(s); return done(s.last_run) }
  if (route === 'POST /resume') {
    const file = body.get('file')
    if (!/\.(pdf|docx|txt)$/i.test(file.name)) fail('Upload a PDF, Word (.docx) or text file.')
    if (file.size > 2 * 1024 * 1024) fail('The demo takes files up to 2 MB.')
    const text = /\.txt$/i.test(file.name) ? (await file.text()).slice(0, 40000) : ''
    s.resume = { filename: file.name, updated_at: now(), text, file: await asDataUrl(file) }
    return done({ filename: file.name, found: details(text) })
  }
  if (route === 'PUT /resume/text') { s.resume = { filename: 'Pasted resume', updated_at: now(), text: body.text }; return done({ filename: 'Pasted resume', found: details(body.text) }) }
  if (route === 'GET /resume') return { text: s.resume?.text || '' }
  if (route === 'GET /jobs/links') return { links: links(url.searchParams) }
  if (route === 'GET /roadmap') {
    const phases = D.roadmap.map((p) => { const steps = p.steps.map((x) => ({ ...x, done: s.steps.includes(x.id) })); return { ...p, steps, done_count: steps.filter((x) => x.done).length } })
    return { phases, total: phases.reduce((n, p) => n + p.steps.length, 0), done: s.steps.length }
  }
  if (route.startsWith('PUT /roadmap/steps/')) {
    const id = url.pathname.split('/').pop()
    s.steps = s.steps.filter((x) => x !== id)
    if (url.searchParams.get('done') === 'true') s.steps.push(id)
    return done({ step_id: id })
  }
  if (route === 'GET /applications') return { applications: s.apps.filter((a) => a.status !== 'skipped') }
  if (route === 'POST /applications') {
    if (body.url && !/^https?:\/\//i.test(body.url)) fail('The job link must start with https:// or http://')
    const match = body.description ? { ...evaluate({ ...body, title: body.role, remote: /remote/i.test(body.location) }, s.skills, s.roles, s.rules), blocked: null, notes: [] } : null
    return done(addApp(s, { ...body, match }))
  }
  const one = url.pathname.match(/^\/applications\/(\d+)$/)
  if (one) {
    const a = s.apps.find((x) => x.id === Number(one[1]) && x.status !== 'skipped') || fail('Application not found')
    if (method === 'GET') return { ...a, answers: answersFor(s, s, a) }
    if (method === 'DELETE') { if (a.source === 'Sample') a.status = 'skipped'; else s.apps = s.apps.filter((x) => x !== a); return done(null) }
    if (method === 'PATCH') {
      if ('cover_letter' in body && body.cover_letter !== a.cover_letter) a.letter_by = 'you'
      Object.assign(a, body)
      if ('status' in body) a.applied_at = FINISHED.includes(a.status) ? a.applied_at || now() : null
      return done(a)
    }
  }
  return fail('This part is not available in the demo.')
}

export async function demoResumeFile() {
  const r = read().resume
  if (!r) fail('No resume saved yet')
  return r.file ? (await fetch(r.file)).blob() : new Blob([r.text], { type: 'text/plain' })
}
