import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App'
import './styles.css'
import './ui-foundation.css'
import './spatial-ui.css'
import './task-ui.css'
import './runtime-ui.css'
import './fleet-ui.css'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
