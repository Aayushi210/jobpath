import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, HashRouter } from 'react-router-dom'
import '@fontsource-variable/anek-latin/standard.css'
import App from './App.jsx'
import './index.css'

// GitHub Pages can only serve one file, so the demo keeps the page in the # part of the address.
const Router = import.meta.env.MODE === 'demo' ? HashRouter : BrowserRouter

createRoot(document.getElementById('root')).render(
  <StrictMode><Router><App /></Router></StrictMode>,
)
