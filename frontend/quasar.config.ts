// Fin Orbit web UI. https://quasar.dev/quasar-cli-vite/quasar-config-file
import { readFileSync } from 'node:fs'
import { defineConfig } from '#q-app'

// `npm run dev` uses the certificate of the local stack (made by its tls-init service) when it is there, so the page is
// served at https://127.0.0.1:9000, the kind of address Telegram knows; without it, plain http.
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
  boot: ['session'], // boot/api.ts is a plain module, not listed here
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
    // the nginx of the local stack already routes /api/* to the services
    proxy: { '/api': { target: 'https://127.0.0.1', secure: false } },
  },
  framework: {
    config: { dark: 'auto' },
    plugins: ['Dialog', 'Notify'],
  },
}))
