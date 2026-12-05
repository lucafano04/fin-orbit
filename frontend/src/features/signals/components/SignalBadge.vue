<template>
  <!-- always the word, never the colour alone; shades dark enough for white text to be read -->
  <q-badge class="text-weight-bold" :color="COLOURS[value]" :label="value.toUpperCase()" />
</template>

<script setup lang="ts">
import type { SignalValue } from '../types/signal-value'

defineProps<{ value: SignalValue }>()

const COLOURS = { buy: 'green-9', hold: 'grey-8', sell: 'negative' }
</script>
