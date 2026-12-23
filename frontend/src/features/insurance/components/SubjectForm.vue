<template>
  <div class="q-gutter-md">
    <div class="row items-center q-gutter-sm">  
      <q-badge :class="['coverage-badge q-pa-xs', `coverage-badge--${coverageType}`]">
        <q-icon :name="meta.icon" size="14px" class="q-mr-xs" />
        {{ meta.label }}
      </q-badge>
      <span class="text-subtitle2">Insured Subject Details</span>
    </div>

    <!-- Coverage Type 1: PersonDetails -->
    <template v-if="coverageType === 1 && personModel">
      <div class="row q-col-gutter-md">
        <div class="col-12 col-sm-6">
          <q-input
            v-model="personModel.first_name"
            outlined
            dense
            label="First Name *"
            :rules="[(v) => Boolean(v?.trim()) || 'First name is required']"
          />
        </div>
        <div class="col-12 col-sm-6">
          <q-input
            v-model="personModel.last_name"
            outlined
            dense
            label="Last Name *"
            :rules="[(v) => Boolean(v?.trim()) || 'Last name is required']"
          />
        </div>
        <div class="col-12 col-sm-4">
          <q-input
            v-model="personModel.birth_place"
            outlined
            dense
            label="Place of Birth *"
            :rules="[(v) => Boolean(v?.trim()) || 'Place of birth is required']"
          />
        </div>
        <div class="col-12 col-sm-4">
          <q-input
            v-model="personModel.birth_date"
            outlined
            dense
            label="Date of Birth *"
            mask="####-##-##"
            placeholder="YYYY-MM-DD"
            :rules="[
              (v) => /^\d{4}-\d{2}-\d{2}$/.test(v || '') || 'Required format: YYYY-MM-DD',
              (v) => isPastDate(v) || 'Date must be in the past',
            ]"
          >
            <template #append>
              <q-icon name="event" class="cursor-pointer">
                <q-popup-proxy cover transition-show="scale" transition-hide="scale">
                  <q-date v-model="personModel.birth_date" mask="YYYY-MM-DD" :options="(d) => d < todaySlash">
                    <div class="row items-center justify-end">
                      <q-btn v-close-popup label="Close" color="primary" flat />
                    </div>
                  </q-date>
                </q-popup-proxy>
              </q-icon>
            </template>
          </q-input>
        </div>
        <div class="col-12 col-sm-4">
          <q-input
            v-model="personModel.tax_code"
            outlined
            dense
            label="Tax Code (optional)"
          />
        </div>
      </div>
    </template>

    <!-- Coverage Type 2: BuildingDetails -->
    <template v-else-if="coverageType === 2 && buildingModel">
      <div class="row q-col-gutter-md">
        <div class="col-12 col-sm-6">
          <q-input
            v-model="buildingModel.address"
            outlined
            dense
            label="Address *"
            :rules="[(v) => Boolean(v?.trim()) || 'Address is required']"
          />
        </div>
        <div class="col-12 col-sm-3">
          <q-input
            v-model="buildingModel.city"
            outlined
            dense
            label="City (optional)"
          />
        </div>
        <div class="col-12 col-sm-3">
          <q-input
            v-model="buildingModel.postal_code"
            outlined
            dense
            label="Postal Code (optional)"
          />
        </div>
      </div>
    </template>

    <!-- Coverage Type 3: EventDetails -->
    <template v-else-if="coverageType === 3 && eventModel">
      <div class="row q-col-gutter-md">
        <div class="col-12 col-sm-5">
          <q-input
            v-model="eventModel.event_name"
            outlined
            dense
            label="Event Name *"
            :rules="[(v) => Boolean(v?.trim()) || 'Event name is required']"
          />
        </div>
        <div class="col-12 col-sm-4">
          <q-input
            v-model="eventModel.location"
            outlined
            dense
            label="Location (optional)"
          />
        </div>
        <div class="col-12 col-sm-3">
          <q-input
            v-model="eventModel.event_date"
            outlined
            dense
            label="Event Date (optional)"
            mask="####-##-##"
            placeholder="YYYY-MM-DD"
            :rules="[
              (v) => !v || /^\d{4}-\d{2}-\d{2}$/.test(v) || 'Required format: YYYY-MM-DD',
            ]"
          >
            <template #append>
              <q-icon name="event" class="cursor-pointer">
                <q-popup-proxy cover transition-show="scale" transition-hide="scale">
                  <q-date v-model="eventModel.event_date" mask="YYYY-MM-DD">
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
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import {
  COVERAGE_TYPE_META,
  type BuildingDetails,
  type CoverageType,
  type EventDetails,
  type InsuredSubject,
  type PersonDetails,
} from '../types/insurance'

const props = defineProps<{
  coverageType: CoverageType
  modelValue: InsuredSubject
}>()

const meta = computed(() => COVERAGE_TYPE_META[props.coverageType])
const todayIso = new Date().toISOString().slice(0, 10)
const todaySlash = todayIso.replaceAll('-', '/')

const personModel = computed(() =>
  props.coverageType === 1 && 'first_name' in props.modelValue ? (props.modelValue as PersonDetails) : null,
)
const buildingModel = computed(() =>
  props.coverageType === 2 && 'address' in props.modelValue ? (props.modelValue as BuildingDetails) : null,
)
const eventModel = computed(() =>
  props.coverageType === 3 && 'event_name' in props.modelValue ? (props.modelValue as EventDetails) : null,
)

function isPastDate(value: string | null | undefined): boolean {
  if (!value || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false
  return value < todayIso
}
</script>
