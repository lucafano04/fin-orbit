<template>
  <q-page>
<!-- 1. Hero Section -->
    <section
      class="hero-section q-px-md q-py-xl"
      :class="isDark ? 'hero-section--dark' : 'hero-section--light'"
    >
      <div class="hero-inner">
        <div class="hero-card q-pa-lg text-left">
          <q-badge color="cyan-10" text-color="white" class="q-mb-md q-px-sm q-py-xs">
            FIN-ORBIT | NEO Impact Insurance
          </q-badge>

          <h1
            class="text-h3 text-weight-bold q-mt-none q-mb-md"
            style="line-height: 1.15"
            :class="isDark ? 'text-white' : 'text-grey-10'"
          >
            Don't wait...<br />...until it's too late
          </h1>

          <p
            class="text-subtitle1 q-mb-lg"
            :class="isDark ? 'text-grey-3' : 'text-grey-9'"
          >
            Insure people, buildings, or events in
            minutes with an instant official PDF certificate.
          </p>

          <div class="row justify-start q-gutter-md q-mb-lg">
            <q-btn
              size="lg"
              color="primary"
              unelevated
              no-caps
              icon="shield"
              label="Calculate Your Quote"
              to="/insurance/quote"
            />
            <q-btn
              size="lg"
              outline
              no-caps
              :color="isDark ? 'white' : 'grey-10'"
              icon="explore"
              label="Explore Plans"
              @click="scrollToSection('choose-your-plan')"
            />
          </div>

          <!-- Trust Strip -->
          <div
            class="row justify-start items-center q-gutter-x-md q-gutter-y-sm text-body2"
            :class="isDark ? 'text-grey-2' : 'text-grey-9'"
          >
            <div v-for="item in trustSignals" :key="item" class="row items-center q-gutter-xs">
              <q-icon name="check_circle" color="positive" size="18px" />
              <span>{{ item }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <div class="q-mx-auto q-pa-md q-gutter-y-xl" style="max-width: 1180px">
      <!-- 2. Trust / KPI Bar -->
      <section class="row q-col-gutter-md q-pt-md">
        <div v-for="kpi in kpis" :key="kpi.label" class="col-12 col-sm-6 col-md-3">
          <q-card flat bordered class="full-height">
            <q-card-section class="row items-center no-wrap q-gutter-sm q-pa-md">
              <q-icon :name="kpi.icon" size="30px" style="color: #0E7490" />
              <div>
                <div class="text-h6 text-weight-bold">{{ kpi.value }}</div>
                <div class="text-body2 text-weight-medium">{{ kpi.label }}</div>
                <div class="text-caption text-grey">{{ kpi.caption }}</div>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </section>

      <!-- 3. What We Protect -->
      <section>
        <div class="text-center q-mb-lg">
          <h2 class="text-h4 text-weight-bold q-my-none">What We Protect</h2>
          <div class="text-subtitle1 text-grey q-mt-xs">
            Tailored coverage guarantees designed around the people, assets, and events you care about.
          </div>
        </div>

        <div class="row q-col-gutter-md">
          <div v-for="item in protectionCards" :key="item.title" class="col-12 col-md-4">
            <q-card
              flat
              bordered
              class="full-height"
              :style="{ borderTop: `4px solid ${item.color}` }"
            >
              <q-card-section class="q-gutter-sm">
                <div class="row items-center q-gutter-sm">
                  <q-icon :name="item.icon" size="32px" :style="{ color: item.color }" />
                  <div class="text-h6 text-weight-bold">{{ item.title }}</div>
                </div>
                <div class="text-body2 text-grey">
                  {{ item.description }}
                </div>
              </q-card-section>
            </q-card>
          </div>
        </div>
      </section>

      <!-- 4. Choose Your Plan -->
      <section id="choose-your-plan">
        <div class="text-center q-mb-lg">
          <h2 class="text-h4 text-weight-bold q-my-none">Choose Your Plan</h2>
          <div class="text-subtitle1 text-grey q-mt-xs">
            Pick targeted protection on specific ESA asteroids or broad coverage over a date window.
          </div>
        </div>

        <div class="row q-col-gutter-lg">
          <!-- ESA Risk Plan -->
          <div class="col-12 col-md-6">
            <q-card flat bordered class="full-height column justify-between q-pa-sm">
              <q-card-section class="q-gutter-md">
                <div class="row items-center justify-between">
                  <q-badge color="primary" label="ESA RISK PLAN" />
                </div>
                <div>
                  <div class="text-h5 text-weight-bold">ESA Risk Plan</div>
                  <div class="text-body2 text-grey q-mt-xs">
                    Targeted protection against specific asteroids tracked by ESA's NEO Coordination Centre.
                  </div>
                </div>

                <q-list dense>
                  <q-item v-for="feature in esaPlanFeatures" :key="feature" class="q-px-none">
                    <q-item-section avatar style="min-width: 28px">
                      <q-icon name="check" color="positive" size="18px" />
                    </q-item-section>
                    <q-item-section class="text-body2">{{ feature }}</q-item-section>
                  </q-item>
                </q-list>
              </q-card-section>

              <q-card-actions class="q-px-md q-pb-md">
                <q-btn
                  outline
                  no-caps
                  color="primary"
                  class="full-width"
                  label="Configure ESA Plan"
                  icon-right="arrow_forward"
                  to="/insurance/quote?plan=esa"
                />
              </q-card-actions>
            </q-card>
          </div>

          <!-- Range Coverage Plan -->
          <div class="col-12 col-md-6">
            <q-card
              flat
              bordered
              class="full-height column justify-between q-pa-sm"
              style="border-color: #0E7490; border-width: 2px"
            >
              <q-card-section class="q-gutter-md">
                <div class="row items-center justify-between">
                  <q-badge color="cyan-10" label="RANGE COVERAGE PLAN" />
                  <q-badge color="primary" label="Recommended" />
                </div>
                <div>
                  <div class="text-h5 text-weight-bold">Range Coverage Plan</div>
                  <div class="text-body2 text-grey q-mt-xs">
                    Broad protection covering all NASA &amp; ESA close approaches within your chosen date window.
                  </div>
                </div>

                <q-list dense>
                  <q-item v-for="feature in rangePlanFeatures" :key="feature" class="q-px-none">
                    <q-item-section avatar style="min-width: 28px">
                      <q-icon name="check" color="positive" size="18px" />
                    </q-item-section>
                    <q-item-section class="text-body2">{{ feature }}</q-item-section>
                  </q-item>
                </q-list>
              </q-card-section>

              <q-card-actions class="q-px-md q-pb-md">
                <q-btn
                  unelevated
                  no-caps
                  color="primary"
                  class="full-width"
                  label="Configure Range Plan"
                  icon-right="arrow_forward"
                  to="/insurance/quote?plan=range"
                />
              </q-card-actions>
            </q-card>
          </div>
        </div>
      </section>

      <!-- 5. How It Works -->
      <section>
        <div class="text-center q-mb-lg">
          <h2 class="text-h4 text-weight-bold q-my-none">How It Works</h2>
        </div>

        <div class="row q-col-gutter-md">
          <div v-for="step in howItWorksSteps" :key="step.number" class="col-12 col-md-4">
            <q-card flat bordered class="full-height">
              <q-card-section class="q-gutter-sm">
                <div class="row items-center justify-between">
                  <q-badge rounded color="primary" class="q-px-sm q-py-xs text-weight-bold" :label="step.number" />
                  <q-icon :name="step.icon" size="28px" style="color: #0E7490" />
                </div>
                <div class="text-subtitle1 text-weight-bold">{{ step.title }}</div>
                <div class="text-body2 text-grey">{{ step.description }}</div>
              </q-card-section>
            </q-card>
          </div>
        </div>
      </section>

      <!-- 6. Live ESA Risk-List -->
      <section id="esa-risk-list">
        <div class="row items-center justify-between q-mb-md">
          <div>
            <h2 class="text-h5 text-weight-bold q-my-none">Live ESA Risk List</h2>
            <div class="text-caption text-grey">
              Real-time orbital risk preview sourced from ESA NEOCC via insurance-pcs
            </div>
          </div>
          <q-btn
            flat
            no-caps
            color="primary"
            icon="refresh"
            label="Refresh"
            :loading="loading"
            @click="loadPreview"
          />
        </div>

        <q-banner v-if="errorMsg" rounded class="bg-red-1 text-red-9 q-mb-md">
          <template #avatar><q-icon name="error" color="negative" /></template>
          {{ errorMsg }}
        </q-banner>

        <q-table
          flat
          bordered
          :rows="previewRows"
          :columns="columns"
          row-key="designation"
          :loading="loading"
          hide-pagination
          :rows-per-page-options="[0]"
          no-data-label="No ESA asteroids available at the moment."
        >
          <template #body-cell-name="slotProps">
            <q-td :props="slotProps">
              <div class="text-weight-medium">
                {{ slotProps.row.name || slotProps.row.designation }}
              </div>
              <div class="text-caption text-grey">{{ slotProps.row.designation }}</div>
            </q-td>
          </template>

          <template #body-cell-vi_max_at="slotProps">
            <q-td :props="slotProps">
              {{ formatDate(slotProps.row.vi_max_at) }}
            </q-td>
          </template>

          <template #body-cell-impact_probability_max="slotProps">
            <q-td :props="slotProps">
              <span>{{ formatOdds(slotProps.row.impact_probability_max) }}</span>
              <q-tooltip v-if="slotProps.row.impact_probability_max !== null && slotProps.row.impact_probability_max !== undefined">
                Exact probability: {{ slotProps.row.impact_probability_max.toExponential(2) }}
              </q-tooltip>
            </q-td>
          </template>

          <template #body-cell-risk="slotProps">
            <q-td :props="slotProps">
              <q-badge
                :class="['risk-badge', `risk-badge--${riskBadge(slotProps.row).color}`]"
                :label="riskBadge(slotProps.row).label"
              />
            </q-td>
          </template>

          <template #body-cell-action="slotProps">
            <q-td :props="slotProps" class="text-right">
              <q-btn
                size="sm"
                outline
                no-caps
                color="primary"
                label="Insure"
                :to="{ path: '/insurance/quote', query: { plan: 'esa', designation: slotProps.row.designation } }"
              />
            </q-td>
          </template>
        </q-table>
      </section>

      <!-- 7. Our Partners -->
      <PartnerCarousel />

      <!-- 8. FAQ Section -->
      <!-- 8. FAQ Section -->
      <section>
        <div class="text-center q-mb-md">
          <h2 class="text-h4 text-weight-bold q-my-none">Frequently Asked Questions</h2>
          <div
            class="text-subtitle1 q-mt-xs"
            :class="isDark ? 'text-grey-4' : 'text-grey-8'"
          >
            Everything you need to know about coverage, claims, and policy terms.
          </div>
        </div>

        <q-list bordered separator class="rounded-borders">
          <q-expansion-item
            v-for="faq in faqs"
            :key="faq.question"
            :label="faq.question"
            header-class="text-subtitle1 text-weight-medium"
          >
            <q-card :class="isDark ? 'bg-grey-10' : 'bg-grey-1'">
              <q-card-section
                class="text-body1 q-pa-md"
                style="line-height: 1.6; white-space: pre-line"
                :class="isDark ? 'text-grey-2' : 'text-grey-9'"
              >
                {{ faq.answer }}
              </q-card-section>
            </q-card>
          </q-expansion-item>
        </q-list>
      </section>

      <!-- Institutional Footer -->
      <footer class="q-pt-md q-pb-xl">
        <q-separator class="q-mb-lg" />
        <div class="row q-col-gutter-md items-center justify-between">
          <div class="col-12 col-md-6">
            <div class="text-subtitle1 text-weight-bold">Fin-Orbit Asteroids Insurance</div>
            <div class="text-caption text-grey">
              Authorized by the Bureau of International and Global Orbital Laws — Reg. No. F1N-02817
            </div>
            <div class="text-caption text-grey q-mt-xs">
              All data are real; the policy algorithms is privately owned and proprietary.<br /> All rights reserved © 2027 Fin-Orbit, Inc.
            </div>
          </div>

          <div class="col-12 col-md-6 row justify-md-end q-gutter-sm">
            <q-btn flat dense no-caps color="primary" label="Get a Quote" to="/insurance/quote" />
            <q-btn flat dense no-caps color="primary" label="My Policies" to="/insurance/policies" />
          </div>
        </div>
      </footer>
    </div>
  </q-page>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useQuasar, type QTableColumn } from 'quasar'
import { ApiError } from '@/boot/api'
import { getEsaRisk } from '../api'
import PartnerCarousel from '../components/PartnerCarousel.vue'
import type { EsaRiskObject } from '../types/insurance'

const $q = useQuasar()
const isDark = computed(() => $q.dark.isActive)

const loading = ref(false)
const errorMsg = ref('')
const totalCount = ref<number | null>(null)
const previewRows = ref<EsaRiskObject[]>([])

const trustSignals = [
  'Instant PDF Certificate',
  'Official ESA & NASA Data',
]

const protectionCards = [
  {
    title: 'Person',
    color: '#097705',
    icon: 'health_and_safety',
    description:
      'Covers personal injury, medical expenses, permanent disability, or loss of life directly caused by a covered NEO impact.',
  },
  {
    title: 'Building',
    color: '#D98628',
    icon: 'apartment',
    description:
      'Covers direct structural damage and reconstruction costs for residential, commercial, or industrial properties.',
  },
  {
    title: 'Event',
    color: '#6D28D9',
    icon: 'stadium',
    description:
      'Covers cancellation, postponement, evacuation, or financial losses for event organizers and ticket holders.',
  },
]

const esaPlanFeatures = [
  'Select specific ESA-monitored asteroids',
  'Custom coverage type (Person, Building, Event) per asteroid',
  'Independent insured sum & subject per object',
  'Choose between protection against EXACT (Impact date) or CUM (Years Range) risk',
]

const rangePlanFeatures = [
  'Covers all NASA & ESA close approaches in your date range',
  'Single, fast configuration for the entire window',
  'Unified insured sum and coverage guarantee',
  'Instant real-time quote calculation',
]

const howItWorksSteps = [
  {
    number: '1',
    icon: 'tune',
    title: 'Choose Plan & Coverage',
    description:
      'Pick targeted ESA asteroid protection or Range date-window coverage, then configure your insured subjects.',
  },
  {
    number: '2',
    icon: 'bolt',
    title: 'Instant Risk Pricing',
    description:
      'Our engine calculates your lump-sum premium in real time using live ESA and NASA orbital telemetry.',
  },
  {
    number: '3',
    icon: 'picture_as_pdf',
    title: 'Download Your Policy PDF',
    description:
      'Finalize in one click and immediately receive your official Fin-Orbit Certificate of Coverage.',
  },
]

const faqs = [
  {
    question: 'How is an asteroid impact verified for a claim?',
    answer:
      'All impact events are independently verified against official ESA and NASA telemetry records, along with supporting claim documentation (such as damage assessments, medical reports, or event cancellation notices) matching the covered window and object. More details are provided in the policy terms and conditions.',
  },
  {
    question: 'When does my coverage start and end?',
    answer:
      'Your coverage window is determined by your selected plan: either the chosen date range (Range Plan) or the active impact window per asteroid (ESA Plan). Protection is secured by a single lump-sum premium paid at issuance.',
  },
  {
    question: 'What is the difference between ESA Risk and Range Coverage?',
    answer:
      'ESA Risk lets you hand-pick individual ESA-monitored asteroids with custom coverage types, subjects, and limits per object. Range Coverage protects against all NASA close approaches and ESA risk events falling within a unified date interval of up to 7 days.',
  },
    {
    question: 'Is there any discount for particualar subjects or regions?',
    answer:
      'Yes. At the moment, we offer a 90% discount on the premium for subjects located in Ukraine, as part of our support for the Ukrainian people during the ongoing conflict against Russian aggression. To obtain this discount, please send us an email with the following subject line: "Request for Ukrainian Subject Discount". Our team will answer your request as soon as possible.\n\n We stand and always will stand with the Ukrainian people in their fight for freedom and sovereignty. 🇮🇹❤️🇺🇦',
  },
  {
    question: "Is the final premium yearly or one-time?",
    answer:
      'The premium is a one-time lump-sum payment for the entire coverage window. There are no recurring payments or renewals. Each policy is valid for the specified period or until the covered asteroid impact event occurs, whichever comes first.',
  },
  {
    question: 'Can I insure multiple subjects under a single policy?',
    answer:
      'Yes. With the ESA Risk Plan, each asteroid item in your quote can protect a different Person, Building, or Event with its own insured limit. The Range Coverage Plan applies a single unified subject and limit across the entire window.',
  },
  {
    question: "Is there any regional restriction on coverage?",
    answer:
      "Yes. We apply regional restrictions based on international sanctions emitted by the United Nations and the European Union. Coverage is not available for subjects located in sanctioned countries or territories. In particular, we do not provide coverage for subjects located in the Russian Federation or connected to Russian entities if subject to UN or EU sanctions."
  },
  {
    question: 'How do I know if my policy is active?',
    answer:
      'Your policy is active from the moment of issuance until the end of the coverage window or until the covered asteroid impact event occurs, whichever comes first.',
  },
  {
    question: 'What happens if an asteroid impact occurs during my coverage period?',
    answer:
      'If an asteroid impact occurs during your coverage period, you can file a claim. Our claims process is designed to be quick and efficient, ensuring that you receive the compensation you deserve as soon as possible.',
  },
  {
    question: 'Can I cancel my policy after purchase?',
    answer:
      'Policies are non-refundable and cannot be canceled after issuance. Please review your coverage details carefully before finalizing your purchase.',
  },
  {
    question: 'Are there any special exclusions I should know about?',
    answer:
      'Standard exclusions apply to objects not listed in the ESA/NASA databases or impacts outside your active coverage window. Additionally, under the Murphy Clause, claims are excluded if damage occurs immediately after finishing a mortgage while tempting fate out loud; under the Buondì® Motta® Clause, coverage is voided if the policyholder publicly denies the existence of a light yet tempting breakfast while invoking an asteroid strike.',
  },
]

const columns: QTableColumn<EsaRiskObject>[] = [
  { name: 'name', label: 'Name / Designation', field: (r) => r.name || r.designation, align: 'left' },
  { name: 'vi_max_at', label: 'Probable Impact Date', field: 'vi_max_at', align: 'left' },
  { name: 'years_range', label: 'Year Range', field: 'years_range', align: 'left' },
  { name: 'impact_probability_max', label: 'Impact Probability', field: 'impact_probability_max', align: 'right' },
  { name: 'risk', label: 'Status / Risk', field: (r) => r.torino_scale ?? 0, align: 'center' },
  { name: 'action', label: '', field: 'designation', align: 'right' },
]

const kpis = computed(() => [
  {
    icon: 'public',
    value: totalCount.value !== null ? String(totalCount.value) : '1500+',
    label: 'Monitored ESA Asteroids',
    caption: 'ESA Risk List catalog',
  },
  {
    icon: 'verified_user',
    value: '€ 55,000,000',
    label: 'Maximum Coverage',
    caption: 'Limit per single object',
  },
  {
    icon: 'schedule',
    value: '24/7',
    label: 'Continuous Monitoring',
    caption: 'Official ESA & NASA data',
  },
  {
    icon: 'description',
    value: 'Instant',
    label: 'Policy Issuance',
    caption: 'Immediate PDF certificate',
  },
])

function formatDate(iso: string): string {
  return iso ? iso.slice(0, 10) : '—'
}

function formatOdds(prob: number | null | undefined): string {
  if (prob === null || prob === undefined || !Number.isFinite(prob)) return '—'
  if (prob <= 0) return 'Negligible'
  const oneIn = Math.round(1 / prob)
  if (oneIn <= 1) return '> 50%'
  return `~1 in ${oneIn.toLocaleString('en-US')}`
}

function scrollToSection(id: string): void {
  const el = document.getElementById(id)
  if (!el) return
  el.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function riskBadge(row: EsaRiskObject): { color: string; label: string } {
  const torino = row.torino_scale ?? 0
  if (torino >= 2 || row.impact_probability_max >= 0.0001) return { color: 'negative', label: 'High' }
  if (torino === 1 || row.impact_probability_max >= 0.00000025) return { color: 'warning', label: 'Elevated' }
  return { color: 'positive', label: 'Monitored' }
}

async function loadPreview(): Promise<void> {
  loading.value = true
  errorMsg.value = ''
  try {
    const resp = await getEsaRisk({ limit: 8, offset: 0 })
    totalCount.value = resp.total
    previewRows.value = resp.items.slice(0, 8)
  } catch (err) {
    errorMsg.value = err instanceof ApiError ? err.message : 'Unable to load ESA asteroids.'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  void loadPreview()
})
</script>

<style scoped>
#choose-your-plan,
#esa-risk-list {
  scroll-margin-top: 64px;
}
.hero-section {
  /* Riempie lo schermo sotto l'header senza diventare troppo bassa o alta */
  height: calc(100vh - 50px);
  min-height: 520px;
  max-height: 860px;
  display: flex;
  align-items: center;
  background-size: cover;
  background-repeat: no-repeat;
  /* Regola la parte verticale da privilegiare (vedi nota sotto) */
  background-position: center 35%;
  transition: background-image 0.25s ease;
}

.hero-inner {
  width: 100%;
  max-width: none; /* toglie il limite a 1180px e avvicina il box a sinistra */
  padding-left: clamp(0px, 3vw, 48px);
}

.hero-card {
  max-width: 580px;
  border-radius: 16px;
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  transition: background-color 0.25s ease, border-color 0.25s ease;
}

.hero-section--light {
  background-image:
    linear-gradient(90deg, rgba(255, 255, 255, 0.12) 0%, rgba(255, 255, 255, 0) 55%),
    url('/images/hero-insurance-day.webp');
}

.hero-section--dark {
  background-image:
    linear-gradient(90deg, rgba(2, 6, 23, 0.4) 0%, rgba(2, 6, 23, 0.1) 60%),
    url('/images/hero-insurance-night.webp');
}


.hero-section--light .hero-card {
  background-color: rgba(255, 255, 255, 0.78);
  border: 1px solid rgba(255, 255, 255, 0.8);
  box-shadow: 0 12px 32px rgba(15, 23, 42, 0.12);
}

.hero-section--dark .hero-card {
  background-color: rgba(2, 6, 23, 0.68);
  border: 1px solid rgba(148, 163, 184, 0.25);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
}

@media (max-width: 599px) {
  .hero-section {
    height: auto;
    min-height: 440px;
    background-position: 70% center;
  }

  .hero-inner {
    padding-left: 0;
  }

  .hero-card {
    max-width: 100%;
    padding: 20px;
  }
}
</style>