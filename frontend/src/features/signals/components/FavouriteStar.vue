<template>
  <!-- .stop.prevent: a click on the star is never a click on what contains it -->
  <q-btn
    flat
    round
    :icon="starred ? 'star' : 'star_border'"
    :class="{ starred }"
    :aria-label="state.label"
    :disable="state.disabled"
    @click.stop.prevent="toggle"
  >
    <q-tooltip>{{ state.label }}</q-tooltip>
  </q-btn>
</template>

<script setup lang="ts">
import { useQuasar } from 'quasar'
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ApiError } from '@/boot/api'
import { useSession } from '@/composables/useSession'
import { loginLocation } from '@/router/redirect'
import { useFavourites } from '../composables/useFavourites'
import { LIMIT_REACHED } from '../reasons'
import { starState } from '../star-state'

const props = defineProps<{ companyId: string }>()

const $q = useQuasar()
const route = useRoute()
const router = useRouter()
const { isLoggedIn } = useSession()
const { loaded, loading, error, has, changing, load, add, remove } = useFavourites()

const starred = computed(() => has(props.companyId))
const state = computed(() =>
  starState({
    signedIn: isLoggedIn.value,
    loaded: loaded.value,
    loading: loading.value,
    changing: changing(props.companyId),
    starred: starred.value,
  }),
)

onMounted(() => void load())

async function toggle(): Promise<void> {
  if (!isLoggedIn.value) {
    $q.dialog({ title: 'Sign in to save favourites', message: 'Favourites are kept with your account.', ok: 'Sign in', cancel: true }).onOk(
      () => void router.push(loginLocation(route.fullPath)),
    )
    return
  }
  try {
    if (!loaded.value) {
      await load() // first show how things stand: the next press changes them
      if (error.value) throw error.value
      return
    }
    await (starred.value ? remove(props.companyId) : add(props.companyId))
  } catch (cause) {
    const failure = cause instanceof ApiError ? cause : null
    $q.notify({ type: 'negative', message: failure?.code === 'favourites_limit_reached' ? LIMIT_REACHED : (failure?.message ?? 'Something went wrong') })
  }
}
</script>

<style scoped>
.starred {
  color: #b45309;
}
body.body--dark .starred {
  color: #f2cd37;
}
</style>
