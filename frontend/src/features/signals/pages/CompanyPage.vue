<template>
  <q-page padding class="q-mx-auto" style="max-width: 40rem">
    <div v-if="problem" class="column items-center q-pa-lg text-center" role="alert">
      <p>{{ problem }}</p>
      <q-btn v-if="retryable" color="primary" label="Retry" @click="refresh" />
    </div>

    <div v-else-if="loading" class="column items-center q-pa-lg" role="status" aria-label="Loading">
      <q-spinner size="3rem" color="primary" />
    </div>

    <q-card v-else-if="data" flat bordered>
      <q-card-section class="row items-center no-wrap">
        <div class="col">
          <h1 class="text-h5 q-ma-none">{{ data.company_name ?? data.company_id }}</h1>
          <div>CEO {{ data.ceo.name ?? data.ceo.id }} · <span class="text-capitalize">{{ data.sign }}</span></div>
        </div>
        <FavouriteStar :company-id="data.company_id" />
      </q-card-section>
      <q-separator />
      <q-card-section>
        <div class="row items-center q-gutter-sm">
          <SignalBadge :value="data.signal" />
          <span>Score {{ data.score.toFixed(2) }}</span>
        </div>
        <ScoreBar class="q-mt-sm" :score="data.score" />
      </q-card-section>
      <q-card-section v-if="data.horoscope_text">
        <h2 class="text-subtitle1 q-my-none">
          <span class="text-capitalize">{{ data.sign }}</span> horoscope for {{ dayOrToday(data.horoscope_date) }}
        </h2>
        <p class="q-mb-none">{{ data.horoscope_text }}</p>
      </q-card-section>
      <q-card-section class="text-caption">Signal for {{ formatDate(data.date) }}</q-card-section>
    </q-card>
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
const retryable = computed(() => !unknown.value && error.value?.status !== 422)
</script>
