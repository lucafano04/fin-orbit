<template>
  <q-page>
    <!-- A. Hero Section -->
    <section
      class="q-px-md q-py-xl text-white text-center"
      style="background: linear-gradient(135deg, #0F172A 0%, #0E7490 100%)"
    >
      <div class="q-mx-auto" style="max-width: 820px">
        <q-badge color="cyan-8" text-color="white" class="q-mb-md q-px-sm q-py-xs">
          FIN-ORBIT | NEO Impact Insurance
        </q-badge>
        <h1 class="text-h3 text-weight-bold q-mt-none q-mb-md">
          Protect What Matters from Asteroids Impacts
        </h1>
        <p class="text-subtitle1 text-grey-3 q-mb-lg">
          Choose the <strong>ESA Risk</strong> plan for targeted protection on specific monitored asteroids,
          or the <strong>RANGE</strong> plan for global coverage across all NASA &amp; ESA objects
          within your selected date window.
        </p>
        <q-btn
          size="lg"
          color="primary"
          unelevated
          no-caps
          icon="shield"
          label="Calculate Your Quote"
          to="/insurance/quote"
        />
      </div>
    </section>

    <div class="q-mx-auto q-pa-md q-gutter-xl" style="max-width: 1180px">
      <!-- B. Sezione KPI -->
      <section class="row q-col-gutter-md q-mt-sm">
        <div v-for="kpi in kpis" :key="kpi.label" class="col-12 col-sm-6 col-md-3">
          <q-card flat bordered class="full-height">
            <q-card-section class="row items-center no-wrap q-gutter-md">
              <q-icon :name="kpi.icon" size="36px" style="color: #0E7490" />
              <div>
                <div class="text-h5 text-weight-bold">{{ kpi.value }}</div>
                <div class="text-subtitle2">{{ kpi.label }}</div>
                <div class="text-caption text-grey">{{ kpi.caption }}</div>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </section>

      <!-- C. Tabella Anteprima Asteroidi ESA -->
      <section>
        <div class="row items-center justify-between q-mb-md">
          <div>
            <h2 class="text-h5 text-weight-bold q-my-none">
              Upcoming Monitored ESA Asteroids
            </h2>
            <div class="text-caption text-grey">
              Official ESA Risk List data via insurance-pcs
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
              {{ formatProb(slotProps.row.impact_probability_max) }}
            </q-td>
          </template>

          <template #body-cell-risk="slotProps">
            <q-td :props="slotProps">
              <q-badge :color="riskBadge(slotProps.row).color" :label="riskBadge(slotProps.row).label" />
            </q-td>
          </template>
        </q-table>

        <div class="row justify-center q-mt-lg">
          <q-btn
            outline
            no-caps
            color="primary"
            icon="tune"
            label="Configure Protection on These Asteroids"
            to="/insurance/quote"
          />
        </div>
      </section>

      <!-- D. Carosello Partner -->
      <PartnerCarousel />
    </div>
  </q-page>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type { QTableColumn } from 'quasar'
import { ApiError } from '@/boot/api'
import { getEsaRisk } from '../api'
import PartnerCarousel from '../components/PartnerCarousel.vue'
import type { EsaRiskObject } from '../types/insurance'

const loading = ref(false)
const errorMsg = ref('')
const totalCount = ref<number | null>(null)
const previewRows = ref<EsaRiskObject[]>([])

const columns: QTableColumn<EsaRiskObject>[] = [
  { name: 'name', label: 'Name / Designation', field: (r) => r.name || r.designation, align: 'left' },
  { name: 'vi_max_at', label: 'VI Max Date', field: 'vi_max_at', align: 'left' },
  { name: 'years_range', label: 'Horizon', field: 'years_range', align: 'left' },
  { name: 'impact_probability_max', label: 'Impact Probability', field: 'impact_probability_max', align: 'right' },
  { name: 'risk', label: 'Status / Risk', field: (r) => r.torino_scale ?? 0, align: 'center' },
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

function formatProb(prob: number): string {
  if (!Number.isFinite(prob)) return '—'
  return prob < 0.0001 ? prob.toExponential(2) : `${(prob * 100).toFixed(4)}%`
}

function riskBadge(row: EsaRiskObject): { color: string; label: string } {
  const torino = row.torino_scale ?? 0
  if (torino >= 2 || row.impact_probability_max >= 0.01) return { color: 'negative', label: 'High' }
  if (torino === 1 || row.impact_probability_max >= 0.0001) return { color: 'warning', label: 'Elevated' }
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
