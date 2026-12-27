<template>
  <svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <path :d="GLYPHS[sign]" />
  </svg>
</template>

<script setup lang="ts">
import { GLYPHS } from '../zodiac'

defineProps<{ sign: string }>()
</script>
