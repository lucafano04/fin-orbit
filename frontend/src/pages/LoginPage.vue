<template>
  <q-page class="column flex-center q-pa-md text-center">
    <h1 class="text-h5">Sign in</h1>
    <p v-if="!clientId">Telegram sign-in is not configured on this server.</p>
    <template v-else-if="serverDown">
      <p role="alert">Sign-in is not available right now: the server is not ready.</p>
      <q-btn color="primary" label="Retry" @click="load" />
    </template>
    <template v-else>
      <p>Use your Telegram account to keep a list of favourite companies.</p>
      <q-btn
        color="primary"
        no-caps
        icon="send"
        label="Sign in with Telegram"
        :disable="script !== 'ready'"
        :loading="script === 'loading' || signingIn"
        @click="signIn"
      />
      <template v-if="script === 'failed'">
        <p class="text-negative q-mt-md">Telegram sign-in could not be loaded.</p>
        <q-btn flat no-caps label="Retry" @click="load" />
      </template>
    </template>
    <q-banner v-if="problem" class="bg-negative text-white q-mt-md" role="alert">{{ problem }}</q-banner>
  </q-page>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ApiError } from '@/boot/api'
import { authAvailable, useSession } from '@/composables/useSession'
import { safeRedirect } from '@/router/redirect'
import { loadTelegram } from '@/telegram'
import type { TelegramAuthData } from '@/types/telegram'

const clientId = Number(import.meta.env.QCLI_TELEGRAM_CLIENT_ID) || 0
const route = useRoute()
const router = useRouter()
const { isLoggedIn, loginWithTelegram } = useSession()
const script = ref<'loading' | 'ready' | 'failed'>('loading')
const serverDown = ref(false)
const signingIn = ref(false)
const problem = ref('')

const leave = () => void router.replace(safeRedirect(route.query.redirect))

// the button works only once the server has said it is ready and Telegram's script is there
async function load() {
  serverDown.value = false
  script.value = 'loading'
  if (!(await authAvailable())) {
    serverDown.value = true
    return
  }
  try {
    await loadTelegram()
    script.value = 'ready'
  } catch {
    script.value = 'failed'
  }
}

// Telegram opens a popup: auth() must be called straight from the click, with nothing awaited before it
function signIn() {
  problem.value = ''
  window.Telegram?.Login.auth({ client_id: clientId, scope: ['profile'] }, (data) => void finish(data))
}

async function finish(data?: TelegramAuthData) {
  if (!data?.id_token) {
    problem.value = 'Telegram sign-in was not completed.'
    return
  }
  signingIn.value = true
  try {
    await loginWithTelegram(data.id_token)
    leave()
  } catch (error) {
    problem.value = error instanceof ApiError ? `Sign-in failed: ${error.message}` : 'Sign-in failed.'
  } finally {
    signingIn.value = false
  }
}

onMounted(() => {
  if (isLoggedIn.value) leave()
  else if (clientId) void load()
})
</script>
