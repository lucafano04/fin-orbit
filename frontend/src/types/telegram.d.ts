// What Telegram's login script (https://oauth.telegram.org/js/telegram-login.js) puts on window
export type TelegramAuthData = { id_token?: string; error?: string }

declare global {
  interface Window {
    Telegram?: {
      Login: { auth(options: { client_id: number; scope: string[] }, callback: (data?: TelegramAuthData) => void): void }
    }
  }
}
