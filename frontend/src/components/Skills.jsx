import { useEffect, useId, useState } from 'react'
import { api } from '../api'

const DRAFT = 'jobpath_draft'
// Skills picked before signing up are carried into the new account.
export const saveDraft = (skills, roles) => { try { sessionStorage.setItem(DRAFT, JSON.stringify({ skills, roles })) } catch { /* storage blocked */ } }
export function takeDraft() {
  try { const d = JSON.parse(sessionStorage.getItem(DRAFT)); sessionStorage.removeItem(DRAFT); return d } catch { return null }
}

let cached
export function useCatalog() {
  const [c, setC] = useState(cached)
  useEffect(() => { if (!cached) api('/catalog').then((d) => { cached = d; setC(d) }).catch(() => {}) }, [])
  return c
}

export function SkillPicker({ skills, onChange, years = false }) {
  const catalog = useCatalog()
  const [text, setText] = useState('')
  const [at, setAt] = useState(0)
  const id = useId()
  const have = new Set(skills.map((s) => s.name.toLowerCase()))
  const q = text.trim().toLowerCase()
  const options = q ? (catalog?.skills || []).filter((s) => s.toLowerCase().includes(q) && !have.has(s.toLowerCase()))
    .sort((a, b) => b.toLowerCase().startsWith(q) - a.toLowerCase().startsWith(q)).slice(0, 6) : []

  function add(value) {
    const names = value.split(/[,\n]/).map((s) => s.trim()).filter((s) => s && !have.has(s.toLowerCase()))
    if (names.length) onChange([...skills, ...[...new Set(names)].map((name) => ({ name, years: null }))])
    setText(''); setAt(0)
  }
  function key(e) {
    if (e.key === 'ArrowDown' && options.length) { e.preventDefault(); setAt((at + 1) % options.length) }
    else if (e.key === 'ArrowUp' && options.length) { e.preventDefault(); setAt((at - 1 + options.length) % options.length) }
    else if (e.key === 'Enter' && q) { e.preventDefault(); add(q.includes(',') ? text : options[at] || text) }
    else if (e.key === 'Backspace' && !text && skills.length) onChange(skills.slice(0, -1))
  }

  return (
    <div className="picker">
      <div className="combo">
        <label htmlFor={id}>Add a skill</label>
        <input id={id} value={text} onChange={(e) => { setText(e.target.value); setAt(0) }} onKeyDown={key} autoComplete="off" role="combobox"
          aria-expanded={options.length > 0} aria-controls={`${id}-list`} aria-activedescendant={options[at] ? `${id}-${at}` : undefined}
          placeholder={skills.length ? 'Add another' : 'Python, Excel, Sales…'} />
        {options.length > 0 && (
          <ul id={`${id}-list`} role="listbox" className="options">
            {options.map((o, i) => (
              <li key={o} id={`${id}-${i}`} role="option" aria-selected={i === at} onMouseDown={(e) => { e.preventDefault(); add(o) }}>{o}</li>
            ))}
          </ul>
        )}
      </div>
      {skills.length > 0 && (
        <ul className="chips" aria-label="Your skills">
          {skills.map((s, i) => (
            <li key={s.name} className="skill">
              <span>{s.name}</span>
              {years && (
                <input type="number" min="0" max="50" step="0.5" value={s.years ?? ''} placeholder="yrs" aria-label={`Years of ${s.name}`}
                  onChange={(e) => onChange(skills.map((x, n) => (n === i ? { ...x, years: e.target.value === '' ? null : Number(e.target.value) } : x)))} />
              )}
              <button type="button" aria-label={`Remove ${s.name}`} onClick={() => onChange(skills.filter((_, n) => n !== i))}>×</button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

export function useSuggestions(skills) {
  const [roles, setRoles] = useState([])
  const names = skills.map((s) => s.name).join('|')
  useEffect(() => {
    if (!names) { setRoles([]); return }
    let live = true
    const t = setTimeout(() => api('/suggest', { method: 'POST', body: { skills: names.split('|') } }).then((d) => live && setRoles(d.roles)).catch(() => {}), 150)
    return () => { live = false; clearTimeout(t) }
  }, [names])
  return roles
}

export function RoleList({ suggestions, picked, onToggle }) {
  return (
    <ul className="roles">
      {suggestions.map((r) => {
        const on = picked.includes(r.title)
        return (
          <li key={r.title}>
            <button type="button" className={on ? 'role on' : 'role'} aria-pressed={on} onClick={() => onToggle(r.title)}>
              <span className="tick" aria-hidden="true">{on ? '✓' : ''}</span>
              <span>
                <b>{r.title}</b>
                <small>You have {r.have.slice(0, 4).join(', ')}{r.have.length > 4 ? ` and ${r.have.length - 4} more` : ''}</small>
                {r.learn.length > 0 && <small>Often also asked for: {r.learn.join(', ')}</small>}
              </span>
            </button>
          </li>
        )
      })}
    </ul>
  )
}
