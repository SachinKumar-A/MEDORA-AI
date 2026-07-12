import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Served by Flask at /doctor (see app/blueprints/doctor_portal.py)
export default defineConfig({
  plugins: [react()],
  base: '/doctor/',
})
