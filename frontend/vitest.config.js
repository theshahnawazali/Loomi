import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

// Used by `npm test`. Vitest picks this file over vite.config.js.
export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.js'],
    css: false,
    restoreMocks: true,
  },
})