<template>
  <q-page class="q-pa-md">
    <div class="q-mx-auto" style="max-width: 1020px">
      <div class="row items-center justify-between q-mb-md">
        <div>
          <h1 class="text-h4 text-weight-bold q-my-none">My Policies</h1>
          <div class="text-caption text-grey">Issued policies history and PDF certificates</div>
        </div>
        <q-btn unelevated no-caps color="primary" icon="add" label="New Quote" to="/insurance/quote" />
      </div>

      <q-banner v-if="errorMsg" rounded class="bg-red-1 text-red-9 q-mb-md">
        <template #avatar><q-icon name="error" color="negative" /></template>
        {{ errorMsg }}
      </q-banner>

      <q-table
        flat
        bordered
        :rows="policies"
        :columns="columns"
        row-key="id"
        :loading="loading"
        :pagination="{ rowsPerPage: 10 }"
        no-data-label="You have not issued any policies yet."
      >
        <template #body-cell-covered="slotProps">
          <q-td :props="slotProps">
            <!-- Row 1: badge for each covered type (Person / Building / Event) -->
            <div class="row items-center q-mb-xs" style="gap: 4px">
              <q-badge
                v-for="tc in getPolicySummary(slotProps.row).typeCounts"
                :key="tc.type"
                :class="['coverage-badge', `coverage-badge--${tc.type}`]"
                style="font-size: 11px; padding: 2px 6px"
              >
                <q-icon :name="COVERAGE_TYPE_META[tc.type].icon" size="12px" class="q-mr-xs" />
                {{ COVERAGE_TYPE_META[tc.type].label }}
                <span v-if="tc.count > 1" class="q-ml-xs">({{ tc.count }})</span>
              </q-badge>
            </div>

            <!-- Row 2: distinct subjects (max 2 inline + optional (+N)) -->
            <div class="text-weight-medium">
              <template v-if="getPolicySummary(slotProps.row).visibleSubjects.length">
                {{ getPolicySummary(slotProps.row).visibleSubjects.join(' · ') }}
                <span
                  v-if="getPolicySummary(slotProps.row).extraSubjectsCount > 0"
                  class="text-grey text-caption q-ml-xs"
                >
                  (+{{ getPolicySummary(slotProps.row).extraSubjectsCount }})
                </span>
              </template>
              <span v-else class="text-grey">—</span>
            </div>

            <!-- Row 3: count of asteroids / objects -->
            <div class="text-caption text-grey">
              {{ getPolicySummary(slotProps.row).metaLine }}
            </div>

            <q-tooltip>
              <div
                v-for="(line, idx) in getPolicySummary(slotProps.row).allLines"
                :key="idx"
              >
                {{ line }}
              </div>
              <div class="text-grey-4 q-mt-xs">Policy ID: {{ slotProps.row.id }}</div>
            </q-tooltip>
          </q-td>
        </template>

        <template #body-cell-policy_type="slotProps">
          <q-td :props="slotProps">
            <q-badge
              :class="['risk-badge', `plan-badge--${slotProps.row.policy_type}`]"
              :label="slotProps.row.policy_type.toUpperCase()"
            />
          </q-td>
        </template>

        <template #body-cell-window="slotProps">
          <q-td :props="slotProps">
            {{ slotProps.row.coverage_start_date }} → {{ slotProps.row.coverage_end_date }}
          </q-td>
        </template>

        <template #body-cell-status="slotProps">
          <q-td :props="slotProps">
            <q-badge
              :class="['risk-badge', statusMeta(slotProps.row.status).cls]"
              :label="statusMeta(slotProps.row.status).label"
            />
          </q-td>
        </template>

        <template #body-cell-total_premium="slotProps">
          <q-td :props="slotProps" class="text-weight-bold">
            € {{ slotProps.row.total_premium.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) }}
          </q-td>
        </template>

        <template #body-cell-actions="slotProps">
          <q-td :props="slotProps" class="text-right">
            <div class="row no-wrap justify-end items-center" style="gap: 4px">
              <q-btn
                flat
                dense
                round
                color="primary"
                icon="visibility"
                aria-label="Policy details"
                @click="openDetails(slotProps.row)"
              >
                <q-tooltip>View covered items</q-tooltip>
              </q-btn>
              <q-btn
                flat
                dense
                no-caps
                color="primary"
                icon="picture_as_pdf"
                label="PDF"
                :loading="downloadingId === slotProps.row.id"
                @click="onDownload(slotProps.row.id)"
              />
            </div>
          </q-td>
        </template>
      </q-table>
      <q-dialog v-model="detailsOpen">
        <q-card v-if="selectedPolicy" style="min-width: 340px; max-width: 680px; width: 100%">
          <q-card-section class="row items-center justify-between">
            <div>
              <div class="text-h6 text-weight-bold">Policy Details</div>
              <div class="text-caption text-grey">ID: {{ selectedPolicy.id }}</div>
            </div>
            <q-btn v-close-popup flat round dense icon="close" />
          </q-card-section>

          <q-separator />

          <q-card-section class="q-gutter-y-md">
            <div class="row items-center" style="gap: 8px">
              <q-badge
                :class="['risk-badge', `plan-badge--${selectedPolicy.policy_type}`]"
                :label="selectedPolicy.policy_type.toUpperCase()"
              />
              <q-badge
                :class="['risk-badge', statusMeta(selectedPolicy.status).cls]"
                :label="statusMeta(selectedPolicy.status).label"
              />
              <span class="text-caption text-grey">
                {{ selectedPolicy.coverage_start_date }} → {{ selectedPolicy.coverage_end_date }}
              </span>
            </div>

            <!-- Dettaglio polizza ESA: ogni asteroide / persona / edificio / evento -->
            <q-list v-if="selectedPolicy.policy_type === 'esa'" bordered separator class="rounded-borders">
              <q-item
                v-for="(item, idx) in asEsaCoverage(selectedPolicy.coverage).items"
                :key="`${item.object.designation}-${idx}`"
              >
                <q-item-section>
                  <q-item-label class="row items-center" style="gap: 6px">
                    <span class="text-weight-medium">{{ item.object.name || item.object.designation }}</span>
                    <q-badge color="primary" outline :label="item.insurance_type.toUpperCase()" />
                    <q-badge
                      :class="['coverage-badge', `coverage-badge--${item.coverage_type}`]"
                      style="font-size: 11px; padding: 2px 6px"
                    >
                      <q-icon :name="COVERAGE_TYPE_META[item.coverage_type].icon" size="12px" class="q-mr-xs" />
                      {{ COVERAGE_TYPE_META[item.coverage_type].label }}
                    </q-badge>
                  </q-item-label>
                  <q-item-label caption>
                    {{ formatSubjectSummary(item.insured_subject) }} • Limit: {{ formatEur(item.coverage_amount) }}
                  </q-item-label>
                  <q-item-label caption>
                    {{ item.coverage_start_date }} → {{ item.coverage_end_date }}
                  </q-item-label>
                </q-item-section>
                <q-item-section side class="text-weight-bold">
                  {{ formatEur(item.premium) }}
                </q-item-section>
              </q-item>
            </q-list>

            <!-- Dettaglio polizza RANGE -->
            <q-card v-else flat bordered class="q-pa-md">
              <div class="row items-center q-mb-xs" style="gap: 6px">
                <q-badge
                  :class="['coverage-badge', `coverage-badge--${asRangeCoverage(selectedPolicy.coverage).coverage_type}`]"
                >
                  <q-icon
                    :name="COVERAGE_TYPE_META[asRangeCoverage(selectedPolicy.coverage).coverage_type].icon"
                    size="12px"
                    class="q-mr-xs"
                  />
                  {{ COVERAGE_TYPE_META[asRangeCoverage(selectedPolicy.coverage).coverage_type].label }}
                </q-badge>
                <span class="text-weight-medium">
                  {{ formatSubjectSummary(asRangeCoverage(selectedPolicy.coverage).insured_subject) }}
                </span>
              </div>
              <div class="text-caption text-grey">
                Limit: {{ formatEur(asRangeCoverage(selectedPolicy.coverage).coverage_amount) }} •
                {{ asRangeCoverage(selectedPolicy.coverage).duration_days }}
                {{ asRangeCoverage(selectedPolicy.coverage).duration_days === 1 ? 'day' : 'days' }} •
                {{ asRangeCoverage(selectedPolicy.coverage).nasa_items.length }} NASA +
                {{ asRangeCoverage(selectedPolicy.coverage).esa_items.length }} ESA objects
              </div>
            </q-card>

            <div class="row justify-between items-center text-subtitle1 text-weight-bold q-pt-xs">
              <span>Total Premium</span>
              <span>{{ formatEur(selectedPolicy.total_premium) }}</span>
            </div>
          </q-card-section>

          <q-separator />

          <q-card-actions align="right">
            <q-btn v-close-popup flat no-caps label="Close" />
            <q-btn
              unelevated
              no-caps
              color="primary"
              icon="picture_as_pdf"
              label="Download PDF"
              :loading="downloadingId === selectedPolicy.id"
              @click="onDownload(selectedPolicy.id)"
            />
          </q-card-actions>
        </q-card>
      </q-dialog>
    </div>
  </q-page>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useQuasar, type QTableColumn } from 'quasar'
import { ApiError } from '@/boot/api'
import { downloadPolicyPdf, listPolicies } from '../api'
import {
  COVERAGE_TYPE_META,
  type CoverageType,
  type EsaCoverageResponse,
  type InsuredSubject,
  type PolicyResponse,
  type RangeCoverageResponse,
} from '../types/insurance'
import { formatSubjectSummary } from '../stores/quoteStore'

interface TypeCount {
  type: CoverageType
  count: number
}

interface PolicySummary {
  typeCounts: TypeCount[]
  visibleSubjects: string[]
  extraSubjectsCount: number
  metaLine: string
  allLines: string[]
}

const $q = useQuasar()
const loading = ref(false)
const errorMsg = ref('')
const policies = ref<PolicyResponse[]>([])
const downloadingId = ref<string | null>(null)

const detailsOpen = ref(false)
const selectedPolicy = ref<PolicyResponse | null>(null)

function openDetails(policy: PolicyResponse): void {
  selectedPolicy.value = policy
  detailsOpen.value = true
}

function asEsaCoverage(cov: PolicyResponse['coverage']): EsaCoverageResponse {
  return cov as EsaCoverageResponse
}

function asRangeCoverage(cov: PolicyResponse['coverage']): RangeCoverageResponse {
  return cov as RangeCoverageResponse
}

function formatEur(value: number): string {
  return `€ ${value.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

function getPolicySummary(row: PolicyResponse): PolicySummary {
  const typeSubjects = new Map<CoverageType, Set<string>>()
  const allSubjects: string[] = []
  const seenSubjects = new Set<string>()

  const addEntry = (type: CoverageType, subject: InsuredSubject | null | undefined) => {
    if (!typeSubjects.has(type)) typeSubjects.set(type, new Set())
    const label = formatSubjectSummary(subject)
    if (label && label !== '—') {
      const normalized = label.toLowerCase()
      typeSubjects.get(type)!.add(normalized)
      // Chiave con il tipo per non unire un edificio e un evento con lo stesso nome
      const uniqueKey = `${type}:${normalized}`
      if (!seenSubjects.has(uniqueKey)) {
        seenSubjects.add(uniqueKey)
        allSubjects.push(label)
      }
    }
  }

  if (row.policy_type === 'esa') {
    const cov = asEsaCoverage(row.coverage)
    const items = cov.items ?? []
    items.forEach((item) => addEntry(item.coverage_type, item.insured_subject))

    const typeCounts: TypeCount[] = ([1, 2, 3] as CoverageType[])
      .filter((t) => typeSubjects.has(t))
      .map((t) => ({ type: t, count: typeSubjects.get(t)!.size }))

    const first = items[0]
    const asteroidLabel = first ? first.object.name || first.object.designation : 'ESA Risk Policy'
    const metaLine =
      items.length === 0
        ? `Issued ${row.created_at.slice(0, 10)}`
        : items.length === 1
          ? `1 asteroid • ${asteroidLabel}`
          : `${items.length} asteroids • ${asteroidLabel} (+${items.length - 1})`

    const allLines = items.map((item) => {
      const name = item.object.name || item.object.designation
      const typeLabel = COVERAGE_TYPE_META[item.coverage_type].label
      const subj = formatSubjectSummary(item.insured_subject)
      return `${name} — ${typeLabel}: ${subj}`
    })

    return {
      typeCounts,
      visibleSubjects: allSubjects.slice(0, 2),
      extraSubjectsCount: Math.max(0, allSubjects.length - 2),
      metaLine,
      allLines,
    }
  }

  const cov = asRangeCoverage(row.coverage)
  addEntry(cov.coverage_type, cov.insured_subject)
  const totalObjects = (cov.nasa_items?.length ?? 0) + (cov.esa_items?.length ?? 0)
  const days = `${cov.duration_days} ${cov.duration_days === 1 ? 'day' : 'days'}`

  return {
    typeCounts: [{ type: cov.coverage_type, count: seenSubjects.size }],
    visibleSubjects: allSubjects,
    extraSubjectsCount: 0,
    metaLine: `${totalObjects} objects • ${days}`,
    allLines: [`${COVERAGE_TYPE_META[cov.coverage_type].label}: ${allSubjects[0] ?? '—'}`],
  }
}

function statusMeta(status: PolicyResponse['status']): { label: string; cls: string } {
  if (status === 'active') return { label: 'Active', cls: 'risk-badge--positive' }
  if (status === 'cancelled') return { label: 'Cancelled', cls: 'risk-badge--negative' }
  return { label: 'Expired', cls: 'status-badge--expired' }
}

const columns: QTableColumn<PolicyResponse>[] = [
  {
  name: 'covered',
  label: 'Coverage / Subject',
  field: (r) => getPolicySummary(r).visibleSubjects[0] ?? getPolicySummary(r).metaLine,
  align: 'left',
  },
  { name: 'policy_type', label: 'Plan', field: 'policy_type', align: 'center', sortable: true },
  { name: 'window', label: 'Coverage Window', field: 'coverage_start_date', align: 'left', sortable: true },
  { name: 'status', label: 'Status', field: 'status', align: 'center', sortable: true },
  { name: 'total_premium', label: 'Premium', field: 'total_premium', align: 'right', sortable: true },
  { name: 'actions', label: '', field: 'id', align: 'right' },
]

async function load(): Promise<void> {
  loading.value = true
  errorMsg.value = ''
  try {
    policies.value = await listPolicies()
  } catch (err) {
    errorMsg.value = err instanceof ApiError ? err.message : 'Unable to load policies.'
  } finally {
    loading.value = false
  }
}

async function onDownload(policyId: string): Promise<void> {
  downloadingId.value = policyId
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
    $q.notify({
      type: 'negative',
      message: err instanceof ApiError ? err.message : 'Failed to download PDF.',
    })
  } finally {
    downloadingId.value = null
  }
}

onMounted(() => {
  void load()
})
</script>
