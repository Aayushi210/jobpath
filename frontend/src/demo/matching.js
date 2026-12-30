// Browser version of backend/app/skills.py, matching.py and kit.py, used only by the public demo.
import D from './data.json'

const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
const pattern = (alias) => {
  const exact = alias.startsWith('=')
  return new RegExp(`(?<![A-Za-z0-9+#])${esc(alias.replace(/^=/, ''))}(?![A-Za-z0-9+#])`, exact ? '' : 'i')
}
const COMPILED = Object.entries(D.skills).map(([n, a]) => [n, a.map(pattern)])
const LOWER = {}
for (const n of Object.keys(D.skills)) LOWER[n.toLowerCase()] = n
for (const [n, a] of Object.entries(D.skills)) for (const x of a) LOWER[x.replace(/^=/, '').toLowerCase()] = n

export const canonical = (s) => { const n = s.trim().split(/\s+/).join(' ').slice(0, 60); return LOWER[n.toLowerCase()] || n }
export const findSkills = (text, extra = []) => [
  ...COMPILED.filter(([, p]) => p.some((r) => r.test(text))).map(([n]) => n),
  ...extra.filter((e) => !(e in D.skills) && pattern(e).test(text)),
]

export function suggestRoles(skills, limit = 6) {
  const have = new Set(skills.map(canonical))
  const out = []
  for (const r of D.roles) {
    const core = r.core.filter((s) => have.has(s)), plus = r.plus.filter((s) => have.has(s))
    if (!core.length && plus.length < 2) continue
    const fit = 0.7 * core.length / r.core.length + 0.3 * Math.min(plus.length, 4) / Math.min(r.plus.length, 4)
    out.push({ title: r.title, fit: Math.round(fit * 100), have: [...core, ...plus], learn: [...r.core, ...r.plus].filter((s) => !have.has(s)).slice(0, 3) })
  }
  return out.sort((a, b) => b.fit - a.fit).slice(0, limit)
}

const GENERIC = new Set(D.generic), NOISE = new Set(D.noise)
function tokens(title) {
  const t = title.toLowerCase().replaceAll('full stack', 'fullstack').replaceAll('generative ai', 'ai').replaceAll('machine learning', 'ml').replaceAll('front-end', 'frontend').replaceAll('back-end', 'backend')
  return [...new Set((t.match(/[a-z0-9+#.]+/g) || []).map((w) => w.replace(/^\.+|\.+$/g, '')).map((w) => D.same[w] || w))].filter((w) => w && !NOISE.has(w))
}

export function titleFit(jobTitle, roles) {
  const job = new Set(tokens(jobTitle))
  let best = 0
  for (const role of roles) {
    for (const t of D.roles.find((r) => r.title.toLowerCase() === role.toLowerCase())?.titles || [role]) {
      const want = tokens(t), spec = want.filter((w) => !GENERIC.has(w)), gen = want.filter((w) => GENERIC.has(w))
      const s = spec.length ? spec.filter((w) => job.has(w)).length / spec.length : 0
      const g = gen.length ? Number(gen.some((w) => job.has(w))) : s
      best = Math.max(best, spec.length ? 0.75 * s + 0.25 * g : 0.6 * g)
    }
  }
  return best
}

export function minYearsAsked(text) {
  const vals = []
  for (const m of text.matchAll(/(\d{1,2})(?:\.\d)?\s*(?:\+|plus)?\s*(?:(?:-|–|to)\s*\d{1,2}\s*\+?\s*)?(?:years|yrs|year)\b/gi)) {
    const near = text.slice(Math.max(0, m.index - 40), m.index + m[0].length + 60).toLowerCase()
    if (near.includes('exp') && Number(m[1]) <= 25) vals.push(Number(m[1]))
  }
  return vals.length ? Math.max(...vals) : null
}

const has = (place, text) => new RegExp(`(?<![a-z])${esc(place.toLowerCase())}(?![a-z])`).test(text.toLowerCase())

export function locationProblem(job, rules) {
  const loc = (job.location || '').trim(), country = rules.country || 'India'
  const cities = (rules.cities || []).filter(Boolean)
  const alias = (c) => D.cityAlias[c.toLowerCase()]
  const inCity = cities.some((c) => has(c, loc) || (alias(c) && has(alias(c), loc)))
  const inCountry = D.country[country][2].some((n) => has(n, loc))
  if (job.remote) {
    if (!rules.modes.includes('remote') && !inCity) return 'remote, and you want office or hybrid'
    const bare = loc.replace(/\b(remote|fully|100%)\b|[()\-,]/gi, '').trim()
    return !bare || inCountry || inCity || D.openToAll.some((w) => loc.toLowerCase().includes(w)) ? '' : `remote, but not open to ${country}`
  }
  if (!rules.modes.includes('onsite')) return 'office job, and you want remote'
  return inCity || (inCountry && (rules.anywhere || !cities.length)) ? '' : 'in a place you did not choose'
}

export function evaluate(job, skills, roles, rules) {
  const names = skills.map((s) => s.name), text = `${job.title}\n${job.description || ''}\n`
  const asked = findSkills(text, names), matched = asked.filter((s) => names.includes(s)), missing = asked.filter((s) => !names.includes(s))
  const t = titleFit(job.title, roles), score = Math.round(100 * (0.45 * t + 0.55 * (asked.length ? matched.length / asked.length : 0.4)))
  const years = minYearsAsked(text), currency = D.country[rules.country || 'India'][0], pay = job.salary_max || job.salary_min
  const where = locationProblem(job, rules)
  let blocked = null
  if ((rules.exclude || []).some((w) => has(w, job.title) || has(w, job.company || ''))) blocked = 'on your exclude list'
  else if (where) blocked = where
  else if (years !== null && rules.max_years != null && years > rules.max_years) blocked = 'asks for more experience than your limit'
  else if (rules.min_salary && pay && job.currency === currency && pay < rules.min_salary) blocked = 'pays less than your minimum'
  else if (t < 0.5) blocked = 'not one of your roles'
  else if (score < (rules.min_score ?? 50)) blocked = 'too few of your skills'
  const notes = []
  if (years === null) notes.push('Experience needed is not stated')
  if (rules.min_salary && !pay) notes.push('Pay is not stated')
  else if (rules.min_salary && job.currency !== currency) notes.push(`Pay is in ${job.currency || 'another currency'}, so your minimum was not checked`)
  return { score, matched, missing, years, notes, blocked }
}

const join = (l) => (l.length === 1 ? l[0] : `${l.slice(0, -1).join(', ')} and ${l.at(-1)}`)
export function basicLetter(user, p, a) {
  const ans = p.answers, matched = (a.match?.matched || []).slice(0, 5)
  let intro = `I would like to apply for the ${a.role} role.`
  if (ans.current_title) intro += ` My current or most recent role is ${ans.current_title}${ans.current_company ? ` at ${ans.current_company}` : ''}${ans.experience ? `, and I have ${ans.experience} years of experience` : ''}.`
  const fit = matched.length ? `Your job description asks for ${join(matched)}, which I have worked with.` : ''
  const line = (...x) => x.filter(Boolean).join(' ')
  return [`Dear ${a.company} hiring team,`, intro, line(fit, ans.proof), line(ans.notice && `My notice period: ${ans.notice.toLowerCase()}.`, 'I would be glad to talk about the role.'),
    `Regards,\n${[user.name, ans.phone, user.email, ans.linkedin, ans.portfolio].filter(Boolean).join('\n')}`].filter(Boolean).join('\n\n')
}

export function answersFor(user, p, a) {
  const years = Object.fromEntries(p.skills.map((s) => [s.name, s.years]))
  return [{ q: 'Full name', a: user.name }, { q: 'Email', a: user.email },
    ...D.questions.filter(([k, , , req]) => p.answers[k] || req).map(([k, , label]) => ({ q: label, a: p.answers[k] || '' })),
    ...(a.match?.matched || []).map((s) => ({ q: `Years of experience in ${s}`, a: years[s] ? String(years[s]) : '' }))]
}
