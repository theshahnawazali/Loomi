import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

// Browser -> /api/* -> Vite dev server -> backend (prefix stripped).
// Same-origin from the browser's point of view, so no CORS setup is needed.
export default defineConfig(({ mode }) => {
  // Reads .env files too (plain process.env does not). Real environment variables win.
  const env = { ...loadEnv(mode, process.cwd(), ''), ...process.env }
  const target = env.VITE_PROXY_TARGET || 'http://localhost:8000'

  return {
    plugins: [react()],
    server: {
      host: true,
      port: 5173,
      // Docker on Windows doesn't forward file-change events; polling fixes hot reload.
      watch: { usePolling: env.CHOKIDAR_USEPOLLING === 'true' },
      proxy: {
        '/api': {
          target,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api/, ''),
        },
      },
    },
  }
})