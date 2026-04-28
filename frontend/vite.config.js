import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/audio-to-transcript': 'http://127.0.0.1:8000',
      '/text-to-structured': 'http://127.0.0.1:8000',
      '/process-consultation': 'http://127.0.0.1:8000',
    },
  },
})
