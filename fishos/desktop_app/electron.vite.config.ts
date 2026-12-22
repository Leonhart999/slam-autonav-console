import { resolve } from 'node:path'
import { defineConfig } from 'electron-vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  main: {
    build: {
      rollupOptions: {
        input: {
          index: resolve('src/main/index.ts'),
          'video-recorder-worker': resolve('src/main/video-recorder-worker.ts'),
          'camera-worker': resolve('src/main/camera-worker.ts'),
        },
      },
    },
  },
  preload: {},
  renderer: {
    resolve: { alias: { '@': resolve('src/renderer/src') } },
    plugins: [react(), tailwindcss()],
    server: { host: '127.0.0.1' },
  },
})
