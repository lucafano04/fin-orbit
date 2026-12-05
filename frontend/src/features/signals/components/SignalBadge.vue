<template>
  <!-- always the word, never the colour alone -->
  <q-badge :color="COLOURS[value]" :label="value.toUpperCase()" />
</template>

<script setup lang="ts">
import type { SignalValue } from '../types/signal-value'

defineProps<{ value: SignalValue }>()

const COLOURS = { buy: 'positive', hold: 'grey', sell: 'negative' }
</script>
