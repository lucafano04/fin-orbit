<template>
  <q-page class="q-pa-md">
    <div class="page">
      <q-btn flat no-caps icon="arrow_back" label="Top companies" class="q-mb-md" to="/companies" />

      <StateMessage v-if="problem" :icon="retryable ? 'cloud_off' : 'travel_explore'" :text="problem" role="alert">
        <q-btn v-if="retryable" unelevated no-caps color="primary" icon="refresh" label="Retry" @click="refresh" />
      </StateMessage>

      <div v-else-if="loading" role="status" aria-label="Loading">
        <q-skeleton height="320px" class="q-mb-md" style="border-radius: 16px" />
        <div class="panels">
          <q-skeleton height="200px" />
          <q-skeleton height="200px" />
        </div>
      </div>

      <template v-else-if="data">
        <SkyPanel class="sky q-mb-md">
          <div class="head">
            <div class="name-card">
              <div class="row items-start no-wrap q-gutter-x-md">
                <h1 class="name text-h4 text-weight-bold q-my-none">{{ data.company_name ?? data.company_id }}</h1>
                <FavouriteStar :company-id="data.company_id" />
              </div>
              <div class="text-subtitle1 q-mt-xs">CEO {{ data.ceo.name ?? data.ceo.id }}</div>
              <div class="row items-center q-gutter-x-sm text-subtitle1">
                <SignGlyph :sign="data.sign" class="signals-accent" />
                <span class="text-capitalize">{{ data.sign }}</span>
              </div>
            </div>
            <ZodiacWheel class="wheel" :label="`Zodiac wheel with ${data.sign} lit`" :active="data.sign" :markers="[{ id: data.company_id, sign: data.sign, signal: data.signal, title }]" />
          </div>
        </SkyPanel>

        <div class="panels">
          <q-card flat bordered>
            <q-card-section>
              <h2 class="text-h6 text-weight-bold q-mt-none q-mb-md">Signal for {{ formatDate(data.date) }}</h2>
              <div class="row items-center q-gutter-x-md q-mb-lg">
                <SignalBadge class="text-subtitle1 q-px-md q-py-sm" :value="data.signal" />
                <span class="text-h5 signals-number">{{ data.score.toFixed(2) }}</span>
              </div>
              <ScoreBar :score="data.score" />
            </q-card-section>
          </q-card>
          <q-card v-if="data.horoscope_text" flat bordered>
            <q-card-section>
              <h2 class="text-h6 text-weight-bold q-mt-none q-mb-md">
                <span class="text-capitalize">{{ data.sign }}</span> horoscope for {{ dayOrToday(data.horoscope_date) }}
              </h2>
              <p class="reading text-subtitle1 q-mb-none">{{ data.horoscope_text }}</p>
            </q-card-section>
          </q-card>
        </div>
      </template>
    </div>
  </q-page>
</template>

<script setup lang="ts">
import { computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { dayOrToday, formatDate } from '@/dates'
import { COMPANY_ID, getCompany } from '../api'
import FavouriteStar from '../components/FavouriteStar.vue'
import ScoreBar from '../components/ScoreBar.vue'
import SignalBadge from '../components/SignalBadge.vue'
import SignGlyph from '../components/SignGlyph.vue'
import SkyPanel from '../components/SkyPanel.vue'
import StateMessage from '../components/StateMessage.vue'
import ZodiacWheel from '../components/ZodiacWheel.vue'
import { useRequest } from '../composables/useRequest'
import { REASONS } from '../reasons'
import type { CompanySignal } from '../types/company-signal'
import type { UnavailableReason } from '../types/unavailable-reason'

const route = useRoute()
const { data, error, loading, run } = useRequest<CompanySignal>()

// the page is reused from one company to the next
const id = computed(() => String(route.params.id))
const valid = computed(() => COMPANY_ID.test(id.value))

function refresh(): void {
  if (valid.value) void run(() => getCompany(id.value))
}
watch(id, refresh, { immediate: true })

const unknown = computed(() => !valid.value || error.value?.status === 404)
// what to say instead of the company
const problem = computed(() => {
  if (unknown.value) return 'Unknown company'
  if (error.value?.status === 422) return REASONS[error.value.code as UnavailableReason] ?? error.value.message
  return error.value?.message ?? null
})
const title = computed(() => `${data.value?.company_name ?? id.value}: ${data.value?.signal}`)
const retryable = computed(() => !unknown.value && error.value?.status !== 422)
</script>

<style scoped>
.page {
  max-width: 1020px;
  margin: 0 auto;
}
.sky {
  overflow: hidden;
  border-radius: 16px;
}
.head {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 260px;
  align-items: center;
  gap: 32px;
  padding: 32px;
}
.name-card {
  justify-self: start;
  max-width: 100%;
  padding: 20px 24px;
  border-radius: 12px;
  background: rgb(255 255 255 / 86%);
}
body.body--dark .name-card {
  background: rgb(2 6 23 / 78%);
}
.name {
  overflow-wrap: break-word;
  min-width: 0;
  text-wrap: balance;
}
.panels {
  display: grid;
  grid-template-columns: 5fr 7fr;
  align-items: start;
  gap: 16px;
}
.panels > :only-child {
  grid-column: 1 / -1;
}
.reading {
  max-width: 65ch;
  line-height: 1.65;
}
@media (max-width: 767px) {
  .head,
  .panels {
    grid-template-columns: minmax(0, 1fr);
  }
  .head {
    gap: 20px;
    padding: 16px;
  }
  .wheel {
    max-width: 260px;
    margin: 0 auto;
  }
  .name-card {
    justify-self: stretch;
  }
  .name {
    font-size: 1.625rem;
    line-height: 1.25;
  }
}
</style>
