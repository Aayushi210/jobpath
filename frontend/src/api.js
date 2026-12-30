// The public demo page has no server: requests are answered in the browser by src/demo.
export const DEMO = import.meta.env.MODE === 'demo'
const demo = import.meta.env.MODE === 'demo' ? import('./demo/server') : null

const TOKEN_KEY = DEMO ? 'jobpath_demo_open' : 'jobpath_token'

export const getToken = () => localStorage.getItem(TOKEN_KEY)
export const setToken = (t) => (t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY))

async function send(path, { method = 'GET', body } = {}) {
  const headers = {}
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`
  const form = body instanceof FormData
  if (body !== undefined && !form) headers['Content-Type'] = 'application/json'
  let res
  try {
    res = await fetch(`/api${path}`, { method, headers, body: body === undefined || form ? body : JSON.stringify(body) })
  } catch {
    throw new Error('Could not reach JobPath. Check your connection and try again.')
  }
  if (res.ok) return res
  if (res.status === 401 && token) {
    setToken(null)
    window.dispatchEvent(new Event('jobpath-logout'))
  }
  let msg
  try { msg = (await res.json()).detail } catch { /* not JSON */ }
  if (Array.isArray(msg)) msg = msg.map((m) => m.msg.replace('Value error, ', '')).join('. ')
  throw new Error(msg || `The request failed (${res.status}). Try again.`)
}

export async function api(path, opts) {
  if (DEMO) return (await demo).demoApi(path, opts)
  const res = await send(path, opts)
  return res.status === 204 ? null : res.json()
}

export async function downloadResume(filename) {
  const blob = DEMO ? await (await demo).demoResumeFile() : await (await send('/resume/file')).blob()
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = filename === 'Pasted resume' ? 'resume.txt' : filename
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 1000)
}
