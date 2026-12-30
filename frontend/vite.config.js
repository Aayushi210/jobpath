import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// `vite build --mode demo` makes the browser-only demo that GitHub Pages serves from /docs.
export default defineConfig(({ mode }) => ({
  plugins: [react()],
  ...(mode === 'demo' && { base: './', build: { outDir: '../docs', emptyOutDir: true } }),
  server: { proxy: { '/api': 'http://localhost:8000' } },
}))
