<template>
  <q-page class="q-pa-md">
    <div class="q-mx-auto" style="max-width: 95vw">
      <div class="row items-center justify-between q-mb-md">
        <div>
          <h1 class="text-h4 text-weight-bold q-my-none">Configure Quote</h1>
          <div class="text-caption text-grey">Choose your plan, configure coverage, and issue your PDF policy</div>
        </div>
        <q-btn flat no-caps icon="arrow_back" label="Back to Insurance" to="/insurance" />
      </div>

      <q-stepper v-model="store.state.step" flat bordered animated color="primary" header-nav>
        <!-- STEP 1: Scelta Piano -->
        <q-step :name="1" title="Plan Selection" icon="shield" :done="store.state.step > 1">
          <div class="text-subtitle1 q-mb-md">
            Select the coverage plan that best fits your needs:
          </div>

          <div class="row q-col-gutter-md">
            <div class="col-12 col-md-6">
              <q-card
                flat
                bordered
                class="cursor-pointer full-height"
                :style="cardStyle(store.state.policyType === 'esa')"
                @click="store.setPolicyType('esa')"
              >
                <q-card-section class="q-gutter-sm">
                  <div class="row items-center justify-between">
                    <q-badge color="primary" label="ESA RISK PLAN" />
                    <q-icon
                      :name="store.state.policyType === 'esa' ? 'radio_button_checked' : 'radio_button_unchecked'"
                      color="primary"
                      size="24px"
                    />
                  </div>
                  <div class="text-h6 text-weight-bold">Targeted Coverage on ESA Asteroids</div>
                  <div class="text-body2 text-grey">
                    Select individual asteroids from the ESA Risk List. Each asteroid can have independent policy type
                    (<strong>EXACT</strong> / <strong>CUM</strong>), coverage type (<strong>Person</strong> /
                    <strong>Building</strong> / <strong>Event</strong>), insured subject, and coverage amount.
                  </div>
                </q-card-section>
              </q-card>
            </div>

            <div class="col-12 col-md-6">
              <q-card
                flat
                bordered
                class="cursor-pointer full-height"
                :style="cardStyle(store.state.policyType === 'range')"
                @click="store.setPolicyType('range')"
              >
                <q-card-section class="q-gutter-sm">
                  <div class="row items-center justify-between">
                    <q-badge color="cyan-10" label="RANGE COVERAGE PLAN" />
                    <q-icon
                      :name="store.state.policyType === 'range' ? 'radio_button_checked' : 'radio_button_unchecked'"
                      color="primary"
                      size="24px"
                    />
                  </div>
                  <div class="text-h6 text-weight-bold">Global Coverage on Date Window</div>
                  <div class="text-body2 text-grey">
                    Automatic protection across all NASA &amp; ESA close approaches or impact risks within a selected
                    date interval (up to 7 days), with a single insured subject and coverage amount.
                  </div>
                </q-card-section>
              </q-card>
            </div>
          </div>

          <q-stepper-navigation>
            <q-btn unelevated no-caps color="primary" label="Continue" icon-right="arrow_forward" @click="store.setStep(2)" />
          </q-stepper-navigation>
        </q-step>

        <!-- STEP 2: Configurazione Copertura -->
        <q-step :name="2" title="Coverage Configuration" icon="tune" :done="store.state.step > 2">
          <!-- Caso A: RANGE -->
          <q-form v-if="store.state.policyType === 'range'" ref="rangeFormRef" class="q-gutter-md" @submit.prevent="goToCheckout">
            <div class="row q-col-gutter-md">
              <div class="col-12 col-sm-6">
                <q-input
                  v-model="store.state.rangeDraft.start_date"
                  outlined
                  dense
                  label="Coverage Start Date *"
                  mask="####-##-##"
                  placeholder="YYYY-MM-DD"
                  :rules="[
                    (v) => /^\d{4}-\d{2}-\d{2}$/.test(v || '') || 'Required format: YYYY-MM-DD',
                  ]"
                  @update:model-value="store.persist()"
                >
                  <template #append>
                    <q-icon name="event" class="cursor-pointer">
                      <q-popup-proxy cover transition-show="scale" transition-hide="scale">
                        <q-date v-model="store.state.rangeDraft.start_date" mask="YYYY-MM-DD" @update:model-value="store.persist()">
                          <div class="row items-center justify-end">
                            <q-btn v-close-popup label="Close" color="primary" flat />
                          </div>
                        </q-date>
                      </q-popup-proxy>
                    </q-icon>
                  </template>
                </q-input>
              </div>

              <div class="col-12 col-sm-6">
                <q-input
                  v-model="store.state.rangeDraft.end_date"
                  outlined
                  dense
                  label="Coverage End Date *"
                  mask="####-##-##"
                  placeholder="YYYY-MM-DD"
                  :rules="[
                    (v) => /^\d{4}-\d{2}-\d{2}$/.test(v || '') || 'Required format: YYYY-MM-DD',
                    (v) => !v || v >= store.state.rangeDraft.start_date || 'Must be >= start date',
                    (v) => rangeDaysCount(store.state.rangeDraft.start_date, v) <= 7 || 'Maximum duration is 7 days',
                  ]"
                  @update:model-value="store.persist()"
                >
                  <template #append>
                    <q-icon name="event" class="cursor-pointer">
                      <q-popup-proxy cover transition-show="scale" transition-hide="scale">
                        <q-date v-model="store.state.rangeDraft.end_date" mask="YYYY-MM-DD" @update:model-value="store.persist()">
                          <div class="row items-center justify-end">
                            <q-btn v-close-popup label="Close" color="primary" flat />
                          </div>
                        </q-date>
                      </q-popup-proxy>
                    </q-icon>
                  </template>
                </q-input>
              </div>
            </div>

            <div class="row q-col-gutter-md items-start">
              <div class="col-12 col-md-7">
                <div class="text-caption text-grey q-mb-xs">Coverage Type</div>
                <q-btn-toggle
                  :model-value="store.state.rangeDraft.coverage_type"
                  spread
                  no-caps
                  unelevated
                  :toggle-color="COVERAGE_TYPE_META[store.state.rangeDraft.coverage_type].color"
                  color="grey-2"
                  text-color="dark"
                  :options="[
                    { label: 'Person', value: 1, icon: 'person' },
                    { label: 'Building', value: 2, icon: 'apartment' },
                    { label: 'Event', value: 3, icon: 'celebration' },
                  ]"
                  @update:model-value="onRangeCoverageTypeChange"
                />
              </div>

              <div class="col-12 col-md-5">
                <div class="text-caption text-grey q-mb-xs">Coverage Amount</div>
                <q-input
                  v-model.number="store.state.rangeDraft.coverage_amount"
                  type="number"
                  outlined
                  dense
                  suffix="€"
                  :rules="[
                    (v) => (typeof v === 'number' && v > 0) || 'Must be greater than 0',
                    (v) => (typeof v === 'number' && v <= 55000000) || 'Maximum coverage € 55,000,000',
                  ]"
                  @update:model-value="store.persist()"
                />
              </div>
            </div>

            <q-card flat bordered class="q-pa-md">
              <SubjectForm
                v-model="store.state.rangeDraft.insured_subject"
                :coverage-type="store.state.rangeDraft.coverage_type"
              />
            </q-card>

            <q-stepper-navigation>
              <q-btn unelevated no-caps color="primary" type="submit" label="Calculate Quote" icon-right="arrow_forward" />
              <q-btn flat no-caps color="grey" label="Back" class="q-ml-sm" @click="store.setStep(1)" />
            </q-stepper-navigation>
          </q-form>

          <!-- Caso B: ESA -->
          <div v-else class="q-gutter-md">
            <div class="row q-col-gutter-md">
              <div class="col-12 col-lg-7">
                <q-banner v-if="esaError" rounded class="bg-red-1 text-red-9 q-mb-sm">
                  <template #avatar><q-icon name="error" color="negative" /></template>
                  {{ esaError }}
                </q-banner>

                <q-table
                  flat
                  bordered
                  title="ESA Risk List Asteroids"
                  :rows="esaRows"
                  :columns="esaColumns"
                  row-key="designation"
                  :filter="esaFilter"
                  :loading="esaLoading"
                  :pagination="{ rowsPerPage: 8 }"
                >
                  <template #top-right>
                    <q-input v-model="esaFilter" dense outlined debounce="250" placeholder="Search asteroid...">
                      <template #append><q-icon name="search" /></template>
                    </q-input>
                  </template>

                  <template #body-cell-name="slotProps">
                    <q-td :props="slotProps">
                      <div class="text-weight-medium">{{ slotProps.row.name || slotProps.row.designation }}</div>
                      <div class="text-caption text-grey">{{ slotProps.row.designation }}</div>
                    </q-td>
                  </template>

                  <template #body-cell-vi_max_at="slotProps">
                    <q-td :props="slotProps">{{ slotProps.row.vi_max_at.slice(0, 10) }}</q-td>
                  </template>

                  <template #body-cell-diameter_m="slotProps">
                    <q-td :props="slotProps">
                      {{ slotProps.row.diameter_m !== null ? `${Math.round(slotProps.row.diameter_m).toLocaleString('en-US')} m` : '—' }}
                    </q-td>
                  </template>

                  <template #body-cell-impact_probability_max="slotProps">
                    <q-td :props="slotProps">
                      <div class="column items-end q-gutter-y-xs">
                        <span>{{ formatOdds(slotProps.row.impact_probability_max) }}</span>
                        <q-badge
                          :class="['risk-badge', `risk-badge--${riskBadge(slotProps.row).color}`]"
                          :label="riskBadge(slotProps.row).label"
                        />
                      </div>
                      <q-tooltip>
                        Exact: {{ slotProps.row.impact_probability_max.toExponential(2) }}
                        <span v-if="slotProps.row.torino_scale !== null"> • Torino: {{ slotProps.row.torino_scale }}</span>
                      </q-tooltip>
                    </q-td>
                  </template>

                  <template #body-cell-actions="slotProps">
                    <q-td :props="slotProps" class="text-right">
                      <template v-if="store.getEsaItem(slotProps.row.designation)">
                        <q-badge label="Added" class="q-mr-sm risk-badge risk-badge--positive" />
                        <q-btn
                          flat
                          dense
                          no-caps
                          color="primary"
                          icon="edit"
                          label="Edit"
                          @click="openEsaDialog(slotProps.row)"
                        />
                      </template>
                      <q-btn
                        v-else
                        unelevated
                        dense
                        no-caps
                        color="primary"
                        icon="add"
                        label="Add"
                        @click="openEsaDialog(slotProps.row)"
                      />
                    </q-td>
                  </template>
                </q-table>
              </div>

              <div class="col-12 col-lg-5">
                <q-card flat bordered>
                  <q-card-section class="row items-center justify-between">
                    <div class="text-subtitle1 text-weight-bold">
                      Selected Asteroids ({{ store.state.esaItems.length }})
                    </div>
                  </q-card-section>
                  <q-separator />

                  <q-card-section v-if="store.state.esaItems.length === 0" class="text-grey text-center q-py-lg">
                    No asteroids selected yet. Click <strong>Add</strong> in the table to configure coverage.
                  </q-card-section>

                  <q-list v-else bordered separator>
                    <q-item v-for="item in store.state.esaItems" :key="item.asteroid.designation">
                      <q-item-section>
                        <q-item-label class="text-weight-medium">
                          {{ item.asteroid.name || item.asteroid.designation }}
                          <q-badge color="primary" outline class="q-ml-xs" :label="item.insurance_type.toUpperCase()" />
                          <q-badge
                            :class="['q-ml-xs coverage-badge', `coverage-badge--${item.coverage_type}`]"
                            :label="COVERAGE_TYPE_META[item.coverage_type].label"
                          />
                        </q-item-label>
                        <q-item-label caption>
                          Subject: {{ formatSubjectSummary(item.insured_subject) }} • Limit:
                          {{ formatEur(item.coverage_amount) }}
                        </q-item-label>
                      </q-item-section>
                      <q-item-section side>
                        <div class="row q-gutter-xs">
                          <q-btn flat round dense icon="edit" color="primary" @click="openEsaDialog(item.asteroid)" />
                          <q-btn
                            flat
                            round
                            dense
                            icon="delete"
                            color="negative"
                            @click="store.removeEsaItem(item.asteroid.designation)"
                          />
                        </div>
                      </q-item-section>
                    </q-item>
                  </q-list>
                </q-card>
              </div>
            </div>

            <q-stepper-navigation>
              <q-btn
                unelevated
                no-caps
                color="primary"
                label="Calculate Quote"
                icon-right="arrow_forward"
                :disable="store.state.esaItems.length === 0"
                @click="goToCheckout"
              />
              <q-btn flat no-caps color="grey" label="Back" class="q-ml-sm" @click="store.setStep(1)" />
            </q-stepper-navigation>

            <EsaItemDialog v-model="dialogOpen" :asteroid="activeAsteroid" />
          </div>
        </q-step>

        <!-- STEP 3: Preventivo & Checkout -->
        <q-step :name="3" title="Quote & Checkout" icon="receipt_long">
          <div class="relative-position" style="min-height: 220px">
            <q-banner v-if="quoteError" rounded class="bg-red-1 text-red-9 q-mb-md">
              <template #avatar><q-icon name="error" color="negative" /></template>
              {{ quoteError }}
              <template #action>
                <q-btn flat no-caps label="Back to configuration" @click="store.setStep(2)" />
              </template>
            </q-banner>

            <!-- Conferma Polizza Emessa -->
            <q-card v-if="store.state.policyResponse" flat bordered class="q-pa-lg text-center q-gutter-md">
              <q-icon name="verified" color="positive" size="64px" />
              <div class="text-h5 text-weight-bold">Policy Issued Successfully!</div>
              <div class="text-body1">
                Policy ID: <strong>{{ store.state.policyResponse.id }}</strong>
              </div>
              <div class="text-caption text-grey">
                Coverage active from {{ store.state.policyResponse.coverage_start_date }} to
                {{ store.state.policyResponse.coverage_end_date }} • Total premium:
                <strong>{{ formatEur(store.state.policyResponse.total_premium) }}</strong>
              </div>
              <div class="row justify-center q-gutter-md q-pt-sm">
                <q-btn
                  unelevated
                  no-caps
                  color="primary"
                  icon="picture_as_pdf"
                  label="Download PDF Certificate"
                  :loading="isDownloadingPdf"
                  @click="onDownloadPdf(store.state.policyResponse.id)"
                />
                <q-btn outline no-caps color="primary" icon="home" label="Back to Home" @click="finishAndGoHome" />
              </div>
            </q-card>

            <!-- Riepilogo Quote & Checkout -->
            <template v-else-if="store.state.quoteResponse">
              <q-card flat bordered class="q-mb-md">
                <q-card-section class="row q-col-gutter-md items-center">
                  <div class="col-12 col-sm-3">
                    <div class="text-caption text-grey">Plan Type</div>
                    <div class="text-subtitle1 text-weight-bold">{{ store.state.quoteResponse.quote_type.toUpperCase() }}</div>
                  </div>
                  <div class="col-12 col-sm-4">
                    <div class="text-caption text-grey">Coverage Window</div>
                    <div class="text-subtitle1 text-weight-medium">
                      {{ store.state.quoteResponse.coverage.coverage_start_date }} →
                      {{ store.state.quoteResponse.coverage.coverage_end_date }}
                    </div>
                  </div>
                  <div class="col-12 col-sm-2">
                    <div class="text-caption text-grey">Covered Objects</div>
                    <div class="text-subtitle1 text-weight-bold">{{ checkoutRows.length }}</div>
                  </div>
                  <div class="col-12 col-sm-3">
                    <div class="text-caption text-grey">Quote ID</div>
                    <div class="text-caption text-weight-medium ellipsis">{{ store.state.quoteResponse.id }}</div>
                  </div>
                </q-card-section>
              </q-card>

              <q-table
                flat
                bordered
                title="Coverage Breakdown"
                :rows="checkoutRows"
                :columns="checkoutColumns"
                row-key="key"
                hide-pagination
                :rows-per-page-options="[0]"
                class="q-mb-md"
              >
                <template #body-cell-coverage="slotProps">
                  <q-td :props="slotProps">
                    <q-badge
                      :class="['coverage-badge', `coverage-badge--${slotProps.row.coverageType}`]"
                      :label="getCoverageMeta(slotProps.row.coverageType).label"
                    />
                  </q-td>
                </template>
                <template #body-cell-amount="slotProps">
                  <q-td :props="slotProps">{{ formatEur(slotProps.row.amount) }}</q-td>
                </template>
                <template #body-cell-premium="slotProps">
                  <q-td :props="slotProps" class="text-weight-bold">{{ formatEur(slotProps.row.premium) }}</q-td>
                </template>
              </q-table>

              <q-banner
                rounded
                class="q-mb-md"
                style="background: rgba(14, 116, 144, 0.12); border: 1px solid rgba(14, 116, 144, 0.35)"
              >
                <div class="row items-center justify-between full-width">
                  <div class="text-subtitle1 text-weight-medium">Calculated Total Premium</div>
                  <div class="text-h5 text-weight-bold" style="color: #0E7490">
                    {{ formatEur(store.state.quoteResponse.total_premium) }}
                  </div>
                </div>
              </q-banner>

              <div class="row items-center justify-between q-gutter-sm">
                <q-btn flat no-caps color="grey" label="Edit Configuration" @click="store.setStep(2)" />
                <q-btn
                  color="positive"
                  size="lg"
                  unelevated
                  no-caps
                  icon="verified_user"
                  label="Finalize & Purchase Policy"
                  :loading="isSubmitting"
                  @click="onPurchasePolicy"
                />
              </div>
            </template>

            <q-inner-loading :showing="isCalculating">
              <q-spinner-orbit size="50px" color="primary" />
              <div class="q-mt-sm text-subtitle2 text-primary">Calculating premium...</div>
            </q-inner-loading>
          </div>
        </q-step>
      </q-stepper>
    </div>
  </q-page>
</template>

<script setup lang="ts">
import { computed, onMounted, onBeforeMount, onBeforeUnmount, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQuasar, type QForm, type QTableColumn } from 'quasar'
import { ApiError } from '@/boot/api'
import { useSession } from '@/composables/useSession'
import { createEsaQuote, createPolicy, createRangeQuote, downloadPolicyPdf, getEsaRisk } from '../api'
import EsaItemDialog from '../components/EsaItemDialog.vue'
import SubjectForm from '../components/SubjectForm.vue'
import { createEmptySubject, formatSubjectSummary, sanitizeSubject, useQuoteStore } from '../stores/quoteStore'
import {
  COVERAGE_TYPE_META,
  type CoverageType,
  type EsaCoverageResponse,
  type EsaRiskObject,
  type RangeCoverageResponse,
} from '../types/insurance'

interface CheckoutRow {
  key: string
  asteroid: string
  source: string
  type: string
  coverageType: CoverageType
  amount: number
  premium: number
}

const $q = useQuasar()
const route = useRoute()
const router = useRouter()
const { isLoggedIn } = useSession()
const store = useQuoteStore()

const rangeFormRef = ref<QForm | null>(null)
const esaLoading = ref(false)
const esaError = ref('')
const esaRows = ref<EsaRiskObject[]>([])
const esaFilter = ref('')

const dialogOpen = ref(false)
const activeAsteroid = ref<EsaRiskObject | null>(null)

const isCalculating = ref(false)
const quoteError = ref('')
const isSubmitting = ref(false)
const isDownloadingPdf = ref(false)

const esaColumns: QTableColumn<EsaRiskObject>[] = [
  { name: 'name', label: 'Asteroid', field: (r) => r.name || r.designation, align: 'left', sortable: true },
  { name: 'vi_max_at', label: 'Probable Impact Date', field: 'vi_max_at', align: 'left', sortable: true },
  { name: 'years_range', label: 'Year Range', field: 'years_range', align: 'left' },
  { name: 'diameter_m', label: 'Diameter', field: (r) => r.diameter_m ?? -1, align: 'right', sortable: true },
  { name: 'impact_probability_max', label: 'Impact Probability', field: 'impact_probability_max', align: 'right', sortable: true },
  { name: 'actions', label: '', field: 'designation', align: 'right' },
]

const checkoutColumns: QTableColumn<CheckoutRow>[] = [
  { name: 'asteroid', label: 'Asteroid', field: 'asteroid', align: 'left' },
  { name: 'source', label: 'Source', field: 'source', align: 'center' },
  { name: 'type', label: 'Type', field: 'type', align: 'center' },
  { name: 'coverage', label: 'Coverage', field: 'coverageType', align: 'center' },
  { name: 'amount', label: 'Limit', field: 'amount', align: 'right' },
  { name: 'premium', label: 'Premium', field: 'premium', align: 'right' },
]

const checkoutRows = computed<CheckoutRow[]>(() => {
  const quote = store.state.quoteResponse
  if (!quote) return []
  if (quote.quote_type === 'esa') {
    const cov = quote.coverage as EsaCoverageResponse
    return cov.items.map((item, idx) => ({
      key: `esa-${item.object.designation}-${idx}`,
      asteroid: item.object.name || item.object.designation,
      source: 'ESA',
      type: item.insurance_type.toUpperCase(),
      coverageType: item.coverage_type,
      amount: item.coverage_amount,
      premium: item.premium,
    }))
  }
  const cov = quote.coverage as RangeCoverageResponse
  const nasaRows: CheckoutRow[] = cov.nasa_items.map((item, idx) => ({
    key: `nasa-${item.object.neo_id}-${idx}`,
    asteroid: item.object.name,
    source: 'NASA',
    type: 'RANGE',
    coverageType: cov.coverage_type,
    amount: cov.coverage_amount,
    premium: item.premium,
  }))
  const esaRowsOut: CheckoutRow[] = cov.esa_items.map((item, idx) => ({
    key: `range-esa-${item.object.designation}-${idx}`,
    asteroid: item.object.name || item.object.designation,
    source: 'ESA',
    type: item.insurance_type.toUpperCase(),
    coverageType: cov.coverage_type,
    amount: cov.coverage_amount,
    premium: item.premium,
  }))
  return [...nasaRows, ...esaRowsOut]
})

function riskBadge(row: EsaRiskObject): { color: string; label: string } {
  const torino = row.torino_scale ?? 0
  if (torino >= 2 || row.impact_probability_max >= 0.0001) return { color: 'negative', label: 'High' }
  if (torino === 1 || row.impact_probability_max >= 0.00000025) return { color: 'warning', label: 'Elevated' }
  return { color: 'positive', label: 'Monitored' }
}

function cardStyle(active: boolean): Record<string, string> {
  return active
    ? { borderColor: '#0E7490', borderWidth: '2px', backgroundColor: 'rgba(14, 116, 144, 0.10)' }
    : {}
}

function rangeDaysCount(start: string, end: string): number {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(start) || !/^\d{4}-\d{2}-\d{2}$/.test(end)) return 1
  const diff = (new Date(end).getTime() - new Date(start).getTime()) / (1000 * 60 * 60 * 24)
  return Math.floor(diff) + 1
}

function formatEur(amount: number): string {
  return `€ ${amount.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

function formatOdds(prob: number | null | undefined): string {
  if (prob === null || prob === undefined || !Number.isFinite(prob)) return '—'
  if (prob <= 0) return 'Negligible'
  const oneIn = Math.round(1 / prob)
  if (oneIn <= 1) return '> 50%'
  return `~1 in ${oneIn.toLocaleString('en-US')}`
}

function applyRouteQuery(): void {
  const planParam = route.query.plan
  if (planParam === 'esa' || planParam === 'range') {
    store.setPolicyType(planParam)
    store.setStep(2)
  }
  const designationParam = route.query.designation
  if (typeof designationParam === 'string' && designationParam.trim()) {
    const match = esaRows.value.find((r) => r.designation === designationParam.trim())
    if (match) openEsaDialog(match)
  }
}

function onRangeCoverageTypeChange(next: CoverageType): void {
  store.state.rangeDraft.coverage_type = next
  store.state.rangeDraft.insured_subject = createEmptySubject(next)
  store.persist()
}

function openEsaDialog(asteroid: EsaRiskObject): void {
  activeAsteroid.value = asteroid
  dialogOpen.value = true
}

async function loadEsaCatalog(): Promise<void> {
  esaLoading.value = true
  esaError.value = ''
  try {
    const resp = await getEsaRisk()
    esaRows.value = resp.items
    const designationParam = route.query.designation
    if (typeof designationParam === 'string' && designationParam.trim()) {
      const match = esaRows.value.find((r) => r.designation === designationParam.trim())
      if (match) openEsaDialog(match)
    }
  } catch (err) {
    esaError.value = err instanceof ApiError ? err.message : 'Unable to load ESA asteroids list.'
  } finally {
    esaLoading.value = false
  }
}

async function goToCheckout(): Promise<void> {
  if (store.state.policyType === 'range') {
    const ok = await rangeFormRef.value?.validate()
    if (!ok) return
  } else if (store.state.esaItems.length === 0) {
    return
  }

  store.setPolicyResponse(null)
  store.setQuoteResponse(null)
  store.setStep(3)
  await calculateQuote()
}

async function calculateQuote(): Promise<void> {
  isCalculating.value = true
  quoteError.value = ''
  try {
    if (store.state.policyType === 'esa') {
      const resp = await createEsaQuote({
        items: store.state.esaItems.map((item) => ({
          designation: item.asteroid.designation,
          insurance_type: item.insurance_type,
          coverage_amount: item.coverage_amount,
          coverage_type: item.coverage_type,
          insured_subject: sanitizeSubject(item.coverage_type, item.insured_subject),
        })),
      })
      store.setQuoteResponse(resp)
    } else {
      const draft = store.state.rangeDraft
      const resp = await createRangeQuote({
        start_date: draft.start_date,
        end_date: draft.end_date,
        coverage_amount: draft.coverage_amount,
        coverage_type: draft.coverage_type,
        insured_subject: sanitizeSubject(draft.coverage_type, draft.insured_subject),
      })
      store.setQuoteResponse(resp)
    }
  } catch (err) {
    quoteError.value = err instanceof ApiError ? err.message : 'Error calculating quote.'
  } finally {
    isCalculating.value = false
  }
}

async function onPurchasePolicy(): Promise<void> {
  const quote = store.state.quoteResponse
  if (!quote) return

  if (!isLoggedIn.value) {
    $q.notify({ type: 'info', message: 'Please sign in to finalize and purchase the policy.' })
    await router.push({ path: '/login', query: { redirect: '/insurance/quote' } })
    return
  }

  isSubmitting.value = true
  try {
    const policy = await createPolicy({ quote_id: quote.id })
    store.setPolicyResponse(policy)
    $q.notify({ type: 'positive', message: 'Policy issued successfully!' })
  } catch (err) {
    const msg = err instanceof ApiError ? err.message : 'Error issuing policy.'
    $q.notify({ type: 'negative', message: msg })
  } finally {
    isSubmitting.value = false
  }
}

async function onDownloadPdf(policyId: string): Promise<void> {
  isDownloadingPdf.value = true
  try {
    const blob = await downloadPolicyPdf(policyId)
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `policy-${policyId}.pdf`
    document.body.appendChild(link)
    link.click()
    link.remove()
    URL.revokeObjectURL(url)
  } catch (err) {
    const msg = err instanceof ApiError ? err.message : 'Unable to download PDF.'
    $q.notify({ type: 'negative', message: msg })
  } finally {
    isDownloadingPdf.value = false
  }
}

function ensureCleanStart(): void {
  if (store.state.policyResponse) {
    store.reset()
  } else if (store.state.step >= 3 && !store.state.quoteResponse) {
    store.setStep(1)
  }
}

async function finishAndGoHome(): Promise<void> {
  store.reset()
  await router.push('/insurance')
}

watch(
  () => [route.query.plan, route.query.designation],
  () => {
    ensureCleanStart()
    applyRouteQuery()
  },
)

onMounted(() => {
  ensureCleanStart()
  applyRouteQuery()
  void loadEsaCatalog()
})

onBeforeUnmount(() => {
  if (store.state.policyResponse) {
    store.reset()
  }
})

function getCoverageMeta(type: CoverageType) {
  return COVERAGE_TYPE_META[type]
}
</script>

<style scoped>
.risk-cell {
  border-left: 4px solid transparent;
}

.risk-cell--negative {
  border-left-color: var(--q-negative);
}

.risk-cell--warning {
  border-left-color: var(--q-warning);
}

/* Evidenzia leggermente tutta la riga per High ed Elevated */
.q-table tbody tr:has(.risk-cell--negative) {
  background-color: rgba(193, 0, 21, 0.08);
}

.q-table tbody tr:has(.risk-cell--warning) {
  background-color: rgba(242, 192, 55, 0.11);
}
</style>