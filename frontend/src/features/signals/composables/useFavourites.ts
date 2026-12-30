// Favourites shared by the stars and the favourites page.
// Changes are shown at once and undone if the server refuses them
import { ref, shallowReactive, shallowRef, watch } from 'vue'
import type { Ref } from 'vue'
import { ApiError } from '../../../boot/api'
import { useSession } from '../../../composables/useSession'
import { deleteFavourite, listFavourites, putFavourite } from '../api'
import type { FavouriteView } from '../types/favourite-view'

const { user, isLoggedIn } = useSession()
const items = shallowRef<FavouriteView[]>([])
const loaded = ref(false)
const loading = ref(false)
const error = shallowRef<ApiError | null>(null)

const pending = shallowReactive(new Set<{ id: string }>()) // changes waiting for the server
let current: { changed: Set<string>; done: Promise<void> } | null = null // last load
let owner = 0 // changes with the user, to ignore late answers

watch(
  () => user.value?.id,
  () => {
    owner++
    current = null
    pending.clear()
    items.value = []
    loaded.value = false
    loading.value = false
    error.value = null
  },
  { flush: 'sync' },
)

const has = (id: string) => items.value.some((item) => item.company_id === id)
// one call at a time per company
const changing = (id: string) => [...pending].some((change) => change.id === id)

async function fetchList(mine: { changed: Set<string> }): Promise<void> {
  try {
    const answer = await listFavourites()
    if (current !== mine) return
    // keep what was changed while loading
    const list = answer.items.filter((item) => !mine.changed.has(item.company_id) || has(item.company_id))
    const added = items.value.filter((item) => mine.changed.has(item.company_id) && !list.some((i) => i.company_id === item.company_id))
    items.value = [...list, ...added]
    loaded.value = true
  } catch (cause) {
    if (current !== mine) return
    error.value = cause instanceof ApiError ? cause : new ApiError(0, 'unknown', 'Something went wrong')
  }
  current = null
  loading.value = false
}

function load({ force = false } = {}): Promise<void> {
  if (!isLoggedIn.value || (loaded.value && !force)) return Promise.resolve()
  if (current && !force) return current.done
  const mine = { changed: new Set([...pending].map((change) => change.id)), done: Promise.resolve() }
  current = mine
  loading.value = true
  error.value = null
  mine.done = fetchList(mine)
  return mine.done
}

async function settle(id: string, send: () => Promise<void>, undo: () => void): Promise<void> {
  const change = { id }
  const asked = owner
  pending.add(change)
  current?.changed.add(id)
  try {
    await send()
  } catch (cause) {
    if (owner === asked) undo()
    throw cause
  } finally {
    pending.delete(change)
  }
}

async function add(id: string): Promise<void> {
  if (changing(id) || has(id)) return
  const asked = owner
  items.value = [...items.value, { company_id: id, company_name: null, added_at: new Date().toISOString(), signal: null, unavailable_reason: null }]
  await settle(
    id,
    async () => {
      const saved = await putFavourite(id)
      if (owner === asked) items.value = items.value.map((item) => (item.company_id === id ? { ...item, ...saved } : item))
    },
    () => {
      items.value = items.value.filter((item) => item.company_id !== id)
    },
  )
}

async function remove(id: string): Promise<void> {
  const at = items.value.findIndex((item) => item.company_id === id)
  const gone = items.value[at]
  if (!gone || changing(id)) return
  items.value = items.value.filter((item) => item !== gone)
  await settle(
    id,
    () => deleteFavourite(id),
    () => {
      if (!has(id)) items.value = [...items.value.slice(0, at), gone, ...items.value.slice(at)]
    },
  )
}

export function useFavourites() {
  return {
    items: items as Readonly<Ref<FavouriteView[]>>,
    loaded: loaded as Readonly<Ref<boolean>>,
    loading: loading as Readonly<Ref<boolean>>,
    error: error as Readonly<Ref<ApiError | null>>,
    has,
    changing,
    load,
    add,
    remove,
  }
}
