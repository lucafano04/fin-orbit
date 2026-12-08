// Dates written the way the browser's locale writes them (`locale` is for the tests).
const DAY = /^\d{4}-\d{2}-\d{2}$/

// takes a calendar day ('2026-12-04', as the API gives them) or a moment (an ISO timestamp)
export function formatDate(value: string, locale?: string): string {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  // a bare day is read as midnight UTC: write it in UTC too, or west of Greenwich it becomes the day before
  return date.toLocaleDateString(locale, DAY.test(value) ? { timeZone: 'UTC' } : {})
}

// 'today' for the browser's own today, the date otherwise
export function dayOrToday(day: string, now = new Date(), locale?: string): string {
  const today = [now.getFullYear(), now.getMonth() + 1, now.getDate()].map((part) => String(part).padStart(2, '0')).join('-')
  return day === today ? 'today' : formatDate(day, locale)
}
