<template>
  <!-- .stop.prevent: a click on the star is never a click on what contains it -->
  <q-btn
    flat
    round
    dense
    :icon="starred ? 'star' : 'star_border'"
    :class="{ 'text-amber-8': starred }"
    :aria-label="label"
    :disable="busy || (isLoggedIn && !loaded)"
    @click.stop.prevent="toggle"
  >
    <q-tooltip>{{ label }}</q-tooltip>
  </q-btn>
</template>

<script setup lang="ts">
import { useQuasar } from 'quasar'
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ApiError } from '@/boot/api'
import { useSession } from '@/composables/useSession'
import { loginLocation } from '@/router/redirect'
import { useFavourites } from '../composables/useFavourites'
import { LIMIT_REACHED } from '../reasons'

const props = defineProps<{ companyId: string }>()

const $q = useQuasar()
const route = useRoute()
const router = useRouter()
const { isLoggedIn } = useSession()
const { loaded, has, load, add, remove } = useFavourites()

const starred = computed(() => has(props.companyId))
const label = computed(() => (starred.value ? 'Remove from favourites' : 'Add to favourites'))
const busy = ref(false)

onMounted(() => void load())

async function toggle(): Promise<void> {
  if (!isLoggedIn.value) {
    $q.dialog({ title: 'Sign in to save favourites', message: 'Favourites are kept with your account.', ok: 'Sign in', cancel: true }).onOk(
      () => void router.push(loginLocation(route.fullPath)),
    )
    return
  }
  busy.value = true
  try {
    await (starred.value ? remove(props.companyId) : add(props.companyId))
  } catch (cause) {
    const error = cause instanceof ApiError ? cause : null
    $q.notify({ type: 'negative', message: error?.code === 'favourites_limit_reached' ? LIMIT_REACHED : (error?.message ?? 'Something went wrong') })
  } finally {
    busy.value = false
  }
}
</script>
