import { expect, it } from 'vitest'
import { ApiError } from '../src/boot/api'
import { COMPANY_ID } from '../src/features/signals/api'
import { useRequest } from '../src/features/signals/composables/useRequest'
import { deferred } from './helpers'

it('only the latest request is shown, whatever order they finish in', async () => {
  const r = useRequest<string>()
  const a = deferred<string>(), b = deferred<string>()
  const first = r.run(() => a.promise), second = r.run(() => b.promise)
  b.resolve('B')
  await second
  a.resolve('A')
  await first
  expect([r.data.value, r.loading.value, r.error.value]).toEqual(['B', false, null])
})

it('a new run hides the old data; a failure is kept and cleared by the next run', async () => {
  const r = useRequest<string>()
  await r.run(async () => 'old')
  const pending = r.run(() => Promise.reject(new ApiError(502, 'upstream_error', 'down')))
  expect([r.data.value, r.loading.value]).toEqual([null, true])
  await pending
  expect([r.error.value?.code, r.loading.value]).toEqual(['upstream_error', false])
  await r.run(async () => 'ok')
  expect([r.data.value, r.error.value]).toEqual(['ok', null])
})

it('only a Wikidata item id is a company id: anything else never reaches the server', () => {
  expect(['Q312', 'Q9999999999'].filter((id) => COMPANY_ID.test(id))).toHaveLength(2)
  expect(['', 'abc', 'q312', 'Q0', 'Q012', 'Q312x', 'Q12345678901', '../Q312'].filter((id) => COMPANY_ID.test(id))).toEqual([])
})
