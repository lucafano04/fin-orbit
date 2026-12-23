<template>
  <q-dialog v-model="dialogOpen" persistent>
    <q-card style="width: 720px; max-width: 95vw">
      <q-card-section class="row items-center justify-between text-white" style="background-color: #0F172A">
        <div>
          <div class="text-h6">{{ asteroidTitle }}</div>
          <div class="text-caption text-grey-4">
            Designation: {{ asteroid?.designation }} • VI Max: {{ formattedViMax }} • Range: {{ asteroid?.years_range }}
          </div>
        </div>
        <q-btn v-close-popup flat round dense icon="close" color="white" />
      </q-card-section>

      <q-form ref="formRef" @submit.prevent="onSave">
        <q-card-section class="q-gutter-md">
          <div class="row q-col-gutter-md">
            <div class="col-12 col-sm-6">
              <div class="text-caption text-grey q-mb-xs">ESA Policy Type</div>
              <q-btn-toggle
                v-model="insuranceType"
                spread
                no-caps
                unelevated
                toggle-color="primary"
                color="grey-2"
                text-color="dark"
                :options="[
                  { label: 'EXACT (Impact date)', value: 'exact' },
                  { label: 'CUM (Years Range)', value: 'cum' },
                ]"
              />
            </div>

            <div class="col-12 col-sm-6">
              <div class="text-caption text-grey q-mb-xs">Coverage Amount</div>
              <q-input
                v-model.number="coverageAmount"
                type="number"
                outlined
                dense
                suffix="€"
                :rules="[
                  (v) => (typeof v === 'number' && v > 0) || 'Must be greater than 0',
                  (v) => (typeof v === 'number' && v <= 55000000) || 'Maximum coverage € 55,000,000',
                ]"
              />
            </div>
          </div>

          <div>
            <div class="text-caption text-grey q-mb-xs">Coverage Type</div>
            <q-btn-toggle
              v-model="coverageType"
              spread
              no-caps
              unelevated
              :toggle-color="COVERAGE_TYPE_META[coverageType].color"
              color="grey-2"
              text-color="dark"
              :options="[
                { label: 'Person', value: 1, icon: 'person' },
                { label: 'Building', value: 2, icon: 'apartment' },
                { label: 'Event', value: 3, icon: 'celebration' },
              ]"
            />
          </div>

          <q-select
            v-if="reusableSubjects.length > 0"
            v-model="selectedPreset"
            :options="reusableSubjects"
            option-label="label"
            outlined
            dense
            clearable
            label="Copy from an existing subject (optional)"
            @update:model-value="applyPreset"
          />

          <SubjectForm v-model="subject" :coverage-type="coverageType" />
        </q-card-section>

        <q-separator />

        <q-card-actions align="right" class="q-pa-md">
          <q-btn v-close-popup flat no-caps label="Cancel" color="grey" />
          <q-btn type="submit" unelevated no-caps label="Save Asteroid" color="primary" icon="check" />
        </q-card-actions>
      </q-form>
    </q-card>
  </q-dialog>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import type { QForm } from 'quasar'
import { createEmptySubject, useQuoteStore, type ConfiguredEsaItem } from '../stores/quoteStore'
import {
  COVERAGE_TYPE_META,
  type CoverageType,
  type EsaInsuranceType,
  type EsaRiskObject,
  type InsuredSubject,
} from '../types/insurance'
import SubjectForm from './SubjectForm.vue'

const props = defineProps<{
  modelValue: boolean
  asteroid: EsaRiskObject | null
}>()

const emit = defineEmits<{
  'update:modelValue': [value: boolean]
  saved: [item: ConfiguredEsaItem]
}>()

const store = useQuoteStore()
const formRef = ref<QForm | null>(null)

const insuranceType = ref<EsaInsuranceType>('exact')
const coverageType = ref<CoverageType>(1)
const coverageAmount = ref<number>(100000)
const subject = ref<InsuredSubject>(createEmptySubject(1))
const selectedPreset = ref<{ label: string; value: InsuredSubject } | null>(null)

const dialogOpen = computed({
  get: () => props.modelValue,
  set: (v: boolean) => emit('update:modelValue', v),
})

const asteroidTitle = computed(() => props.asteroid?.name || props.asteroid?.designation || 'Configure Asteroid')
const formattedViMax = computed(() => (props.asteroid?.vi_max_at ? props.asteroid.vi_max_at.slice(0, 10) : '—'))
const reusableSubjects = computed(() => store.getExistingSubjectsByType(coverageType.value))

watch(
  () => [props.modelValue, props.asteroid] as const,
  ([open, asteroid]) => {
    if (!open || !asteroid) return
    selectedPreset.value = null
    const existing = store.getEsaItem(asteroid.designation)
    if (existing) {
      insuranceType.value = existing.insurance_type
      coverageType.value = existing.coverage_type
      coverageAmount.value = existing.coverage_amount
      subject.value = JSON.parse(JSON.stringify(existing.insured_subject)) as InsuredSubject
    } else {
      insuranceType.value = 'exact'
      coverageType.value = 1
      coverageAmount.value = 100000
      subject.value = createEmptySubject(1)
    }
  },
)

watch(coverageType, (next, prev) => {
  if (next === prev) return
  selectedPreset.value = null
  const existing = props.asteroid ? store.getEsaItem(props.asteroid.designation) : undefined
  if (existing && existing.coverage_type === next) {
    subject.value = JSON.parse(JSON.stringify(existing.insured_subject)) as InsuredSubject
  } else {
    subject.value = createEmptySubject(next)
  }
})

function applyPreset(preset: { label: string; value: InsuredSubject } | null): void {
  if (!preset) return
  subject.value = JSON.parse(JSON.stringify(preset.value)) as InsuredSubject
}

async function onSave(): Promise<void> {
  if (!props.asteroid) return
  const valid = await formRef.value?.validate()
  if (!valid) return

  const configured: ConfiguredEsaItem = {
    asteroid: props.asteroid,
    insurance_type: insuranceType.value,
    coverage_type: coverageType.value,
    coverage_amount: coverageAmount.value,
    insured_subject: JSON.parse(JSON.stringify(subject.value)) as InsuredSubject,
  }
  store.addOrUpdateEsaItem(configured)
  emit('saved', configured)
  dialogOpen.value = false
}
</script>
