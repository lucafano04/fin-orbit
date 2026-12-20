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
        no-data-label="You have not issued any policies yet."
      >
        <template #body-cell-policy_type="slotProps">
          <q-td :props="slotProps">
            <q-badge color="primary" :label="slotProps.row.policy_type.toUpperCase()" />
          </q-td>
        </template>

        <template #body-cell-window="slotProps">
          <q-td :props="slotProps">
            {{ slotProps.row.coverage_start_date }} → {{ slotProps.row.coverage_end_date }}
          </q-td>
        </template>

        <template #body-cell-total_premium="slotProps">
          <q-td :props="slotProps" class="text-weight-bold">
            € {{ slotProps.row.total_premium.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) }}
          </q-td>
        </template>

        <template #body-cell-actions="slotProps">
          <q-td :props="slotProps" class="text-right">
            <q-btn
              flat
              dense
              no-caps
              color="primary"
              icon="picture_as_pdf"
              label="Download PDF"
              :loading="downloadingId === slotProps.row.id"
              @click="onDownload(slotProps.row.id)"
            />
          </q-td>
        </template>
      </q-table>
    </div>
  </q-page>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useQuasar, type QTableColumn } from 'quasar'
import { ApiError } from '@/boot/api'
import { downloadPolicyPdf, listPolicies } from '../api'
import type { PolicyResponse } from '../types/insurance'

const $q = useQuasar()
const loading = ref(false)
const errorMsg = ref('')
const policies = ref<PolicyResponse[]>([])
const downloadingId = ref<string | null>(null)

const columns: QTableColumn<PolicyResponse>[] = [
  { name: 'id', label: 'Policy ID', field: 'id', align: 'left' },
  { name: 'policy_type', label: 'Plan', field: 'policy_type', align: 'center' },
  { name: 'window', label: 'Coverage Window', field: 'coverage_start_date', align: 'left' },
  { name: 'status', label: 'Status', field: 'status', align: 'center' },
  { name: 'total_premium', label: 'Premium', field: 'total_premium', align: 'right' },
  { name: 'actions', label: 'Certificate', field: 'id', align: 'right' },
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
