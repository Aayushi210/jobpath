import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'

export default function Auth({ mode, onAuth }) {
  const signup = mode === 'signup'
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  async function submit(e) {
    e.preventDefault()
    setError(''); setBusy(true)
    try {
      await onAuth(await api(signup ? '/auth/signup' : '/auth/login', { method: 'POST', body: signup ? form : { email: form.email, password: form.password } }))
    } catch (err) { setError(err.message); setBusy(false) }
  }

  return (
    <main className="narrow">
      <h1>{signup ? 'Create your account' : 'Log in'}</h1>
      <form className="panel stack" onSubmit={submit}>
        {signup && <label>Full name<input required value={form.name} onChange={set('name')} autoComplete="name" /></label>}
        <label>Email<input type="email" required value={form.email} onChange={set('email')} autoComplete="email" /></label>
        <label>Password{signup && <small>At least 8 characters</small>}
          <input type="password" required minLength={signup ? 8 : 1} value={form.password} onChange={set('password')} autoComplete={signup ? 'new-password' : 'current-password'} />
        </label>
        {error && <p className="error" role="alert">{error}</p>}
        <button className="btn" disabled={busy}>{busy ? 'One moment…' : signup ? 'Create account' : 'Log in'}</button>
      </form>
      <p>{signup ? <>Already have an account? <Link to="/login">Log in</Link></> : <>New here? <Link to="/signup">Create an account</Link></>}</p>
    </main>
  )
}
