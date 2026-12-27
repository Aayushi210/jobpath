import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { RoleList, SkillPicker, saveDraft, useSuggestions } from '../components/Skills'

export default function Landing() {
  const [skills, setSkills] = useState([])
  const [roles, setRoles] = useState([])
  const suggestions = useSuggestions(skills)
  const navigate = useNavigate()
  const toggle = (t) => setRoles((r) => (r.includes(t) ? r.filter((x) => x !== t) : [...r, t]))

  return (
    <main className="landing">
      <section className="hero">
        <div>
          <h1>Tell us what you can do. We’ll line up the jobs.</h1>
          <p>JobPath finds jobs that fit your skills and rules, fills your To do list, and prepares each application. You check it and press Apply.</p>
        </div>
        <form className="panel try" onSubmit={(e) => { e.preventDefault(); saveDraft(skills, roles); navigate('/signup') }}>
          <SkillPicker skills={skills} onChange={setSkills} />
          {suggestions.length > 0
            ? <><h2>Roles that suit you</h2><RoleList suggestions={suggestions.slice(0, 3)} picked={roles} onToggle={toggle} /></>
            : <p className="muted">{skills.length ? 'Add one or two more skills to see roles that suit you.' : 'Add two or three skills to see roles that suit you.'}</p>}
          <button className="btn" disabled={!skills.length}>Save my skills and sign up</button>
        </form>
      </section>
      <section className="lanes-demo" aria-label="How the board works">
        <div className="lane todo"><h2>To do</h2><p>Jobs that match your rules arrive here with a cover letter and your answers ready.</p></div>
        <div className="lane doing"><h2>In progress</h2><p>Open the job page, copy your answers across, attach your resume and submit.</p></div>
        <div className="lane done"><h2>Finished</h2><p>Every application you sent, with follow-up dates and how each one turned out.</p></div>
      </section>
      <section className="panel stack">
        <h2>Not ready for the role yet?</h2>
        <p>Upload your resume and choose a target role. JobPath scores it, shows what is missing, and gives you a weekly plan with free lessons and mini projects.</p>
        <div><Link className="btn plain" to="/signup">Get my career plan</Link></div>
      </section>
    </main>
  )
}
