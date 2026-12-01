import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// In production Django serves the build from /static/ (hashed names, cached for a year by the CDN).
export default defineConfig(({ command }) => ({
  base: command === 'build' ? '/static/' : '/',
  plugins: [react()],
  server: {
    port: 5173,
    proxy: { '/api': 'http://127.0.0.1:8000', '/health': 'http://127.0.0.1:8000', '/static': 'http://127.0.0.1:8000' },
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
    target: 'es2022',
    cssCodeSplit: true,
    rollupOptions: {
      output: {
        // Libraries change less often than our code; a separate file stays cached across deploys.
        manualChunks(id: string) {
          if (/node_modules\/(react|react-dom|scheduler|react-router)\//.test(id)) return 'react'
          if (id.includes('@tanstack/react-query') || id.includes('@tanstack/query-core')) return 'query'
          if (id.includes('lucide-react')) return 'icons'
        },
      },
    },
  },
  test: { environment: 'node', include: ['src/**/*.test.ts'] },
}))
