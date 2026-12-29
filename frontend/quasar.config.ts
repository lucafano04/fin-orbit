import { readFileSync } from 'node:fs'
import { defineConfig } from '#q-app'

// same certificate as nginx, the Telegram login wants https
function devHttps() {
  try {
    return {
      key: readFileSync('../infra/nginx/certs/127.0.0.1.key'),
      cert: readFileSync('../infra/nginx/certs/127.0.0.1.crt'),
    }
  } catch {
    return undefined
  }
}

export default defineConfig(() => ({
  boot: ['session'],
  css: ['app.css'],
  extras: ['roboto-font', 'material-icons'],
  build: {
    typescript: { strict: true, vueShim: true },
    vueRouterMode: 'history',
  },
  devServer: {
    host: '127.0.0.1',
    port: 9000,
    https: devHttps(),
    open: false,
    proxy: { '/api': { target: 'https://127.0.0.1', secure: false } },
  },
  framework: {
    config: { dark: 'auto' },
    plugins: ['Dialog', 'Notify'],
  },
}))
