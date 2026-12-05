// Types of the variables compiled into the page. https://quasar.dev/quasar-cli-vite/handling-import-meta-env
interface ImportMetaEnv {
  // id of the Telegram bot (public); the Docker build takes it from TELEGRAM_CLIENT_ID of the .env
  readonly QCLI_TELEGRAM_CLIENT_ID?: string
}
