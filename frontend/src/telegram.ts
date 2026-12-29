// Loads Telegram's login script, only where it is needed (the sign-in page). A failed load leaves nothing behind, so
// that trying again really tries again.
const SRC = 'https://oauth.telegram.org/js/telegram-login.js'

let loading: Promise<void> | null = null

export function loadTelegram(): Promise<void> {
  loading ??= new Promise<void>((resolve, reject) => {
    const script = document.createElement('script')
    script.src = SRC
    script.async = true
    const fail = () => {
      script.remove()
      loading = null
      reject(new Error('Telegram sign-in could not be loaded'))
    }
    script.onload = () => (window.Telegram?.Login ? resolve() : fail())
    script.onerror = fail
    document.head.appendChild(script)
  })
  return loading
}
