<template>
  <q-badge :class="['risk-badge', `risk-badge--${TONES[value]}`]" :label="value.toUpperCase()" />
</template>

<script setup lang="ts">
import type { SignalValue } from '../types/signal-value'

defineProps<{ value: SignalValue }>()

const TONES = { buy: 'positive', hold: 'warning', sell: 'negative' }
</script>
