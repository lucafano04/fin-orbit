<template>
  <q-page padding class="q-mx-auto" style="max-width: 50rem">
    <h1 class="text-h5 q-mt-none">Top companies</h1>

    <div v-if="loading" class="column items-center q-pa-lg text-center" role="status">
      <q-spinner size="3rem" color="primary" />
      <p class="q-mt-md">The first ranking of the day can take up to a minute</p>
    </div>

    <div v-else-if="error" class="column items-center q-pa-lg text-center" role="alert">
      <p>{{ error.message }}</p>
      <q-btn color="primary" label="Retry" @click="refresh" />
    </div>

    <template v-else-if="data">
      <p class="text-caption">Signals of {{ formatDate(data.date) }}</p>
      <p v-if="!data.items.length">No signals today.</p>
      <q-list v-else bordered separator>
        <q-item v-for="item in data.items" :key="item.company_id">
          <q-item-section>
            <q-item-label>
              <router-link :to="`/companies/${item.company_id}`" style="color: inherit">{{ item.company_name ?? item.company_id }}</router-link>
            </q-item-label>
            <q-item-label caption>CEO {{ item.ceo.name ?? item.ceo.id }} · <span class="text-capitalize">{{ item.sign }}</span></q-item-label>
          </q-item-section>
          <q-item-section side class="items-end">
            <SignalBadge :value="item.signal" />
            <q-item-label caption>{{ item.score.toFixed(2) }}</q-item-label>
          </q-item-section>
          <q-item-section side>
            <FavouriteStar :company-id="item.company_id" />
          </q-item-section>
        </q-item>
      </q-list>

      <q-expansion-item v-if="data.skipped.length" class="q-mt-md" :label="`${data.skipped.length} companies skipped`">
        <q-list separator>
          <q-item v-for="company in data.skipped" :key="company.company_id">
            <q-item-section>
              <q-item-label>{{ company.company_name ?? company.company_id }}</q-item-label>
              <q-item-label caption>{{ REASONS[company.reason] }}</q-item-label>
            </q-item-section>
          </q-item>
        </q-list>
      </q-expansion-item>
    </template>
  </q-page>
</template>

<script setup lang="ts">
import { formatDate } from '@/dates'
import { getTop } from '../api'
import FavouriteStar from '../components/FavouriteStar.vue'
import SignalBadge from '../components/SignalBadge.vue'
import { useRequest } from '../composables/useRequest'
import { REASONS } from '../reasons'
import type { TopResponse } from '../types/top-response'

const { data, error, loading, run } = useRequest<TopResponse>()
const refresh = () => void run(getTop)
refresh()
</script>
