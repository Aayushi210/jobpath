import { useCallback, useEffect, useState } from 'react'
import { NavLink, Navigate, Route, Routes, useNavigate } from 'react-router-dom'
import { DEMO, api, getToken, setToken } from './api'
import { takeDraft } from './components/Skills'
import Landing from './pages/Landing'
import Auth from './pages/Auth'
import Board from './pages/Board'
import Setup from './pages/Setup'
import Roadmap from './pages/Roadmap'
import JobFinder from './pages/JobFinder'
import AIHelper from './pages/AIHelper'

export default function App() {
  const [user, setUser] = useState(null)
  const [hunt, setHunt] = useState(null)
  const [loading, setLoading] = useState(!!getToken())
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const load = useCallback(async () => {
    const [u, h] = await Promise.all([api('/me'), api('/hunt')])
    setHunt(h); setUser(u)
    return h
  }, [])

  useEffect(() => {
    if (!getToken()) return
    load().catch((e) => { if (getToken()) setError(e.message) }).finally(() => setLoading(false))
  }, [load])

  useEffect(() => {
    const out = () => { setUser(null); setHunt(null); navigate('/login') }
    window.addEventListener('jobpath-logout', out)
    return () => window.removeEventListener('jobpath-logout', out)
  }, [navigate])

  async function onAuth(data) {
    setToken(data.token)
    const draft = takeDraft()
    // Saved before the app switches to the signed-in view, so setup opens on the right step.
    if (draft && !(await api('/hunt')).skills.length) await api('/hunt', { method: 'PUT', body: draft })
    const h = await load()
    navigate(h.setup_done ? '/app' : '/app/setup')
  }

  function logout() { setToken(null); setUser(null); setHunt(null); navigate('/') }

  if (loading) return <p className="center muted">Loading…</p>
  if (error) return <div className="center"><p className="error">{error}</p><button className="btn" onClick={() => location.reload()}>Try again</button></div>

  async function startDemo({ sample, draft }) {
    if (sample) await api('/demo/seed', { method: 'POST' })
    else await api('/hunt', { method: 'PUT', body: draft })
    setToken('demo')
    navigate((await load()).setup_done ? '/app' : '/app/setup')
  }

  const page = (el) => (user && hunt ? el : <Navigate to={DEMO ? '/' : '/login'} />)
  const home = hunt?.setup_done ? '/app' : '/app/setup'
  return (
    <>
      {DEMO && <p className="demobar">This is a demo with made-up jobs. What you enter stays in this browser and is not sent anywhere.</p>}
      <header className="topbar">
        <NavLink to={user ? home : '/'} className="brand">JobPath</NavLink>
        {user ? (
          <nav aria-label="Main">
            <NavLink to="/app" end>Board</NavLink>
            <NavLink to="/app/search">Search job sites</NavLink>
            {!DEMO && <NavLink to="/app/writing">Writing help</NavLink>}
            <NavLink to="/app/guide">Guide</NavLink>
            <NavLink to="/app/setup">My profile</NavLink>
            <button className="link quiet" onClick={logout}>{DEMO ? 'Leave demo' : 'Log out'}</button>
          </nav>
        ) : !DEMO && (
          <nav aria-label="Main"><NavLink to="/login">Log in</NavLink></nav>
        )}
      </header>
      <Routes>
        <Route path="/" element={user ? <Navigate to={home} /> : <Landing startDemo={DEMO ? startDemo : null} />} />
        <Route path="/login" element={user || DEMO ? <Navigate to={home} /> : <Auth key="login" mode="login" onAuth={onAuth} />} />
        <Route path="/signup" element={user || DEMO ? <Navigate to={home} /> : <Auth key="signup" mode="signup" onAuth={onAuth} />} />
        <Route path="/app" element={page(hunt?.setup_done ? <Board hunt={hunt} setHunt={setHunt} /> : <Navigate to="/app/setup" />)} />
        <Route path="/app/setup" element={page(<Setup hunt={hunt} setHunt={setHunt} email={user?.email} onDeleted={logout} />)} />
        <Route path="/app/search" element={page(<JobFinder hunt={hunt} />)} />
        <Route path="/app/writing" element={page(<AIHelper hunt={hunt} />)} />
        <Route path="/app/guide" element={page(<Roadmap />)} />
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </>
  )
}
