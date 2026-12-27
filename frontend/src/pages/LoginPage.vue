<template>
  <q-page
    class="signin-page column flex-center q-pa-md"
    :class="isDark ? 'signin-page--dark' : 'signin-page--light'"
  >
    <q-card
      flat
      bordered
      class="signin-card full-width q-pa-lg text-center"
      :class="isDark ? 'signin-card--dark' : 'signin-card--light'"
    >
      <!-- header card -->
      <div class="column items-center q-mb-md">
        <div
          class="signin-brand-badge flex flex-center q-mb-md"
          :class="isDark ? 'signin-brand-badge--dark' : 'signin-brand-badge--light'"
        >
          <q-icon :name="isInsuranceRedirect ? 'shield' : 'rocket_launch'" size="28px" />
        </div>
        <h1 class="text-h5 text-weight-bold q-my-none">
          {{ isInsuranceRedirect ? 'Sign in to continue' : 'Sign in to Fin Orbit' }}
        </h1>
        <p class="signin-subtitle text-body2 q-mt-sm q-mb-none">
          <template v-if="!clientId">
            Telegram sign-in is not configured on this server.
          </template>
          <template v-else-if="isInsuranceRedirect">
            Connect your Telegram account to issue your policy and access your PDF certificates.
          </template>
          <template v-else>
            Use your Telegram account to save favourite companies and manage your asteroid policies.
          </template>
        </p>
      </div>

      <!-- Fast list of benefits for authenticated users -->
      <div
        v-if="clientId && !serverDown"
        class="signin-perks row justify-center q-mb-lg"
        style="gap: 8px"
      >
        <div class="signin-perk row items-center no-wrap">
          <q-icon name="star_outline" size="15px" class="q-mr-xs" />
          <span>Favourite companies</span>
        </div>
        <div class="signin-perk row items-center no-wrap">
          <q-icon name="description" size="15px" class="q-mr-xs" />
          <span>Policies &amp; PDFs</span>
        </div>
      </div>

      <!-- Server down -->
      <template v-if="clientId && serverDown">
        <div class="signin-error q-pa-md rounded-borders text-body2 q-mb-md" role="alert">
          Sign-in is not available right now: the server is not ready.
        </div>
        <q-btn
          unelevated
          no-caps
          color="primary"
          icon="refresh"
          label="Retry"
          class="full-width"
          @click="load"
        />
      </template>

      <!-- Azione principale Telegram -->
      <template v-else-if="clientId">
        <q-btn
          unelevated
          no-caps
          class="tg-btn full-width"
          :disable="script !== 'ready'"
          :loading="script === 'loading' || signingIn"
          @click="signIn"
        >
          <svg
            class="tg-btn__icon q-mr-sm"
            viewBox="0 0 24 24"
            aria-hidden="true"
            fill="currentColor"
          >
            <path
              d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"
            />
          </svg>
          <span>Sign in with Telegram</span>
        </q-btn>

        <div v-if="script === 'failed'" class="q-mt-md">
          <div class="signin-error q-pa-sm rounded-borders text-caption q-mb-sm" role="alert">
            Telegram sign-in script could not be loaded.
          </div>
          <q-btn flat dense no-caps color="primary" icon="refresh" label="Retry" @click="load" />
        </div>

        <p class="signin-caption text-caption q-mt-md q-mb-none">
          We only request your basic Telegram profile. No phone number required.
        </p>
      </template>

      <!-- Authentication error -->
      <div
        v-if="problem"
        class="signin-error row items-center no-wrap text-left q-pa-sm q-mt-md rounded-borders text-body2"
        role="alert"
      >
        <q-icon name="error_outline" size="18px" class="q-mr-sm" style="flex-shrink: 0" />
        <span>{{ problem }}</span>
      </div>

      <!-- Exit link -->
      <div class="q-mt-lg">
        <q-btn
          flat
          dense
          no-caps
          size="sm"
          icon="arrow_back"
          label="Back to Fin Orbit"
          class="signin-back-link"
          to="/"
        />
      </div>
    </q-card>
  </q-page>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { ApiError } from '@/boot/api'
import { authAvailable, useSession } from '@/composables/useSession'
import { safeRedirect } from '@/router/redirect'
import { loadTelegram } from '@/telegram'
import type { TelegramAuthData } from '@/types/telegram'

const clientId = Number(import.meta.env.QCLI_TELEGRAM_CLIENT_ID) || 0
const $q = useQuasar()
const route = useRoute()
const router = useRouter()
const { isLoggedIn, loginWithTelegram } = useSession()

const isDark = computed(() => $q.dark.isActive)
const targetPath = computed(() => safeRedirect(route.query.redirect))
const isInsuranceRedirect = computed(() => targetPath.value.startsWith('/insurance'))

const script = ref<'loading' | 'ready' | 'failed'>('loading')
const serverDown = ref(false)
const signingIn = ref(false)
const problem = ref('')

const leave = () => void router.replace(targetPath.value)

// the button works only once the server has said it is ready and Telegram's script is there
async function load() {
  problem.value = ''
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
  if (!window.Telegram?.Login?.auth) {
    problem.value = 'Telegram sign-in is unavailable. Please disable blockers or retry.'
    return
  }
  window.Telegram.Login.auth({ client_id: clientId, scope: ['profile'] }, (data) => void finish(data))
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

<style scoped>
.signin-page--dark {
  background: radial-gradient(circle at 50% 35%, rgba(2, 116, 179, 0.14), transparent 55%);
}

.signin-page--light {
  background: radial-gradient(circle at 50% 35%, rgba(2, 116, 179, 0.08), transparent 55%);
}

.signin-card {
  max-width: 440px;
  border-radius: 16px;
}

.signin-card--dark {
  background-color: #0f172a;
  border-color: rgba(148, 163, 184, 0.2);
  color: #f8fafc;
  box-shadow: 0 20px 45px rgba(0, 0, 0, 0.45);
}

.signin-card--light {
  background-color: #ffffff;
  border-color: rgba(15, 23, 42, 0.1);
  color: #0f172a;
  box-shadow: 0 18px 40px rgba(15, 23, 42, 0.08);
}

.signin-brand-badge {
  width: 56px;
  height: 56px;
  border-radius: 14px;
}

.signin-brand-badge--dark {
  background-color: rgba(56, 189, 248, 0.14);
  color: #38bdf8;
  border: 1px solid rgba(56, 189, 248, 0.28);
}

.signin-brand-badge--light {
  background-color: rgba(2, 116, 179, 0.1);
  color: #0274b3;
  border: 1px solid rgba(2, 116, 179, 0.22);
}

.signin-card--dark .signin-subtitle {
  color: #cbd5e1;
}

.signin-card--light .signin-subtitle {
  color: #475569;
}

.signin-perk {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 999px;
}

.signin-card--dark .signin-perk {
  background-color: rgba(148, 163, 184, 0.12);
  color: #cbd5e1;
}

.signin-card--light .signin-perk {
  background-color: #f1f5f9;
  color: #475569;
}

.tg-btn {
  background-color: #0274b3;
  color: #ffffff;
  border-radius: 10px;
  min-height: 46px;
  font-weight: 600;
  font-size: 15px;
  transition: background-color 0.15s ease;
}

.tg-btn:hover:not(:disabled) {
  background-color: #026399;
}

.tg-btn__icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

.signin-card--dark .signin-caption,
.signin-card--dark .signin-back-link {
  color: #94a3b8;
}

.signin-card--light .signin-caption,
.signin-card--light .signin-back-link {
  color: #64748b;
}

.signin-card--dark .signin-error {
  background-color: #3b1d24;
  color: #fca5a5;
  border: 1px solid rgba(248, 113, 113, 0.28);
}

.signin-card--light .signin-error {
  background-color: #fee2e2;
  color: #991b1b;
  border: 1px solid #fecaca;
}
</style>