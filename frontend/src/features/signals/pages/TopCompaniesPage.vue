<template>
  <q-page>
    <SkyPanel>
      <div class="hero-inner">
        <div class="hero-card">
          <h1 class="hero-title text-h3 text-weight-bold q-mt-none q-mb-md">Some fortunes are written in the stars</h1>
          <p class="text-subtitle1 q-mb-lg">
            Every day we read the horoscope of the CEOs behind the world's largest companies and turn it into a signal: buy, hold or sell.
          </p>
          <div class="row q-gutter-md">
            <q-btn size="lg" color="primary" unelevated no-caps icon="leaderboard" label="See today's ranking" @click="showRanking" />
            <q-btn size="lg" outline no-caps icon="star" label="Your favourites" to="/favourites" />
          </div>
          <!-- the key to the wheel, with today's totals -->
          <div v-if="items.length" class="row items-center q-mt-lg text-body2" style="gap: 8px 24px">
            <div v-for="signal in SIGNALS" :key="signal" :class="['row items-center no-wrap', `signal-${signal}`]" style="gap: 8px">
              <span class="key" />
              <span class="signals-number">{{ count(signal) }} {{ signal }}</span>
            </div>
          </div>
        </div>
        <ZodiacWheel class="wheel" :label="wheelLabel" :markers="markers" />
      </div>
    </SkyPanel>

    <div class="content">
      <section id="ranking">
        <div class="row items-end justify-between q-mb-md">
          <div>
            <h2 class="text-h4 text-weight-bold q-my-none">Top companies</h2>
            <div class="text-body2 signals-muted q-mt-xs">
              Biggest market cap first<template v-if="data">. Signals of {{ formatDate(data.date) }}</template>
            </div>
          </div>
        </div>

        <q-card v-if="loading" flat bordered role="status">
          <div class="q-pa-md text-body2 signals-muted">The first ranking of the day can take up to a minute</div>
          <q-linear-progress indeterminate aria-hidden="true" />
          <div v-for="n in 5" :key="n" class="row items-center no-wrap q-pa-md" aria-hidden="true">
            <q-skeleton type="QAvatar" size="40px" class="q-mr-md" />
            <div class="col">
              <q-skeleton type="text" width="35%" />
              <q-skeleton type="text" width="50%" />
            </div>
            <q-skeleton type="QBadge" />
          </div>
        </q-card>

        <StateMessage v-else-if="error" icon="cloud_off" :text="error.message" role="alert">
          <q-btn unelevated no-caps color="primary" icon="refresh" label="Retry" @click="refresh" />
        </StateMessage>

        <template v-else-if="data">
          <StateMessage v-if="!items.length" icon="nights_stay" text="No signals today." />
          <q-list v-else bordered separator class="rounded-borders">
            <SignalRow
              v-for="(item, index) in items"
              :id="item.company_id"
              :key="item.company_id"
              :rank="index + 1"
              :name="item.company_name"
              :signal="item"
              :market-cap="usd.format(item.market_cap.amount)"
            >
              CEO {{ item.ceo.name ?? item.ceo.id }} · <span class="text-capitalize">{{ item.sign }}</span>
              <template #action><FavouriteStar :company-id="item.company_id" /></template>
            </SignalRow>
          </q-list>

          <q-list v-if="data.skipped.length" bordered class="rounded-borders q-mt-md">
            <q-expansion-item icon="visibility_off" :label="`${data.skipped.length} ${data.skipped.length === 1 ? 'company' : 'companies'} skipped`">
              <q-separator />
              <q-item v-for="company in data.skipped" :key="company.company_id">
                <q-item-section>
                  <q-item-label>{{ company.company_name ?? company.company_id }}</q-item-label>
                  <q-item-label class="text-body2 signals-muted">{{ REASONS[company.reason] }}</q-item-label>
                </q-item-section>
              </q-item>
            </q-expansion-item>
          </q-list>
        </template>
      </section>

      <!-- the real first company of the day, one step at a time -->
      <section v-if="first" class="q-mt-xl q-pt-lg">
        <h2 class="text-h4 text-weight-bold q-mt-none q-mb-xs">How a signal is made</h2>
        <div class="text-body2 signals-muted q-mb-md">Today's reading of {{ first.company_name ?? first.company_id }}, step by step.</div>
        <q-card flat bordered>
          <ol class="steps">
            <li>
              <div class="text-h6">{{ first.ceo.name ?? first.ceo.id }}</div>
              <div class="text-body2 signals-muted">Wikidata tells us who the CEO is, and when they were born.</div>
            </li>
            <li>
              <div class="text-h6 text-capitalize">{{ first.sign }}</div>
              <div class="text-body2 signals-muted">The birth date gives the zodiac sign.</div>
            </li>
            <li>
              <div class="text-h6 signals-number">{{ first.score.toFixed(2) }}</div>
              <div class="text-body2 signals-muted q-mb-md">The mood of the sign's daily horoscope, from -1 to +1.</div>
              <ScoreBar compact :score="first.score" />
            </li>
            <li>
              <SignalBadge class="q-my-xs" :value="first.signal" />
              <div class="text-body2 signals-muted q-mt-xs">The score becomes the signal.</div>
              <q-btn flat dense no-caps class="signals-accent q-mt-sm" label="Read the horoscope" icon-right="arrow_forward" :to="`/companies/${first.company_id}`" />
            </li>
          </ol>
        </q-card>
      </section>
    </div>
  </q-page>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { formatDate } from '@/dates'
import { getTop } from '../api'
import FavouriteStar from '../components/FavouriteStar.vue'
import ScoreBar from '../components/ScoreBar.vue'
import SignalBadge from '../components/SignalBadge.vue'
import SignalRow from '../components/SignalRow.vue'
import SkyPanel from '../components/SkyPanel.vue'
import StateMessage from '../components/StateMessage.vue'
import ZodiacWheel from '../components/ZodiacWheel.vue'
import { useRequest } from '../composables/useRequest'
import { REASONS } from '../reasons'
import type { SignalValue } from '../types/signal-value'
import type { TopResponse } from '../types/top-response'

const { data, error, loading, run } = useRequest<TopResponse>()
const refresh = () => void run(getTop)
refresh()

const SIGNALS: SignalValue[] = ['buy', 'hold', 'sell']
const items = computed(() => data.value?.items ?? [])
const first = computed(() => items.value[0])
const count = (signal: SignalValue) => items.value.filter((item) => item.signal === signal).length

const markers = computed(() =>
  items.value.map((item, index) => ({
    id: item.company_id,
    sign: item.sign,
    signal: item.signal,
    label: String(index + 1),
    title: `${item.company_name ?? item.company_id}: ${item.sign}, ${item.signal}`,
  })),
)
const wheelLabel = computed(() => ['Zodiac wheel with each company on the sign of its CEO', ...markers.value.map((marker) => marker.title)].join('. '))

const usd = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', notation: 'compact', maximumFractionDigits: 1 })

function showRanking(): void {
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  document.getElementById('ranking')?.scrollIntoView({ behavior: still ? 'auto' : 'smooth' })
}
</script>

<style scoped>
.hero-inner {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 460px);
  align-items: center;
  gap: 48px;
  max-width: 1180px;
  margin: 0 auto;
  padding: 40px 16px;
}
.hero-card {
  max-width: 560px;
  padding: 28px;
  border: 1px solid rgb(255 255 255 / 80%);
  border-radius: 16px;
  background: rgb(255 255 255 / 86%);
  box-shadow: 0 12px 32px rgb(15 23 42 / 12%);
}
body.body--dark .hero-card {
  border-color: rgb(148 163 184 / 25%);
  background: rgb(2 6 23 / 78%);
  box-shadow: 0 12px 32px rgb(0 0 0 / 35%);
}
.hero-title {
  line-height: 1.15;
  text-wrap: balance;
}
.key {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: var(--signal);
}
.content {
  max-width: 1180px;
  margin: 0 auto;
  padding: 40px 16px 64px;
}
#ranking {
  scroll-margin-top: 66px;
}
.steps {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  margin: 0;
  padding: 0;
  list-style: none;
}
.steps li {
  position: relative;
  padding: 24px;
}
.steps li + li {
  border-left: 1px solid rgb(148 163 184 / 30%);
}
.steps li + li::before {
  content: '';
  position: absolute;
  top: 30px;
  left: -6px;
  width: 11px;
  height: 11px;
  border: solid rgb(148 163 184 / 60%);
  border-width: 1px 1px 0 0;
  background: var(--signals-surface);
  transform: rotate(45deg);
}
@media (max-width: 1023px) {
  .hero-inner {
    grid-template-columns: minmax(0, 1fr) minmax(0, 340px);
    gap: 24px;
  }
  .steps {
    grid-template-columns: 1fr;
  }
  .steps li {
    padding: 16px 20px;
  }
  .steps li + li {
    border-top: 1px solid rgb(148 163 184 / 30%);
    border-left: 0;
  }
  .steps li + li::before {
    top: -6px;
    left: 26px;
    transform: rotate(135deg);
  }
}
@media (max-width: 767px) {
  .hero-inner {
    grid-template-columns: minmax(0, 1fr);
    padding-block: 20px 32px;
  }
  .hero-card {
    max-width: none;
    padding: 20px;
  }
  .hero-title {
    font-size: 2.125rem;
  }
  .wheel {
    max-width: 360px;
    margin: 0 auto;
  }
}
</style>
