<template>
  <!-- the three zones are the signals, the mark is this score; the words below say the same without colour -->
  <div role="img" :aria-label="`Score ${score.toFixed(2)} on a scale from -1 to +1. ${LEGEND}.`" :class="{ compact }">
    <div class="bar">
      <div class="zone signal-sell" :style="{ width: `${percent(SELL_AT)}%` }" />
      <div class="zone signal-hold" :style="{ width: `${percent(BUY_AT) - percent(SELL_AT)}%` }" />
      <div class="zone signal-buy col" />
      <div class="mark" :style="{ left: `${percent(score)}%` }" />
    </div>
    <template v-if="!compact">
      <div class="row justify-between text-caption signals-number"><span>-1</span><span>0</span><span>+1</span></div>
      <div class="text-body2 signals-muted q-mt-sm">{{ LEGEND }}</div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { BUY_AT, percent, SELL_AT } from '../score-scale'

defineProps<{ score: number; compact?: boolean }>()

const LEGEND = `Sell up to ${SELL_AT} · Hold between ${SELL_AT} and ${BUY_AT} · Buy from ${BUY_AT}`
</script>

<style scoped>
.bar {
  position: relative;
  display: flex;
  gap: 2px;
  height: 14px;
  margin: 8px 0;
}
.zone {
  background: var(--signal);
}
.zone:first-child {
  border-radius: 4px 0 0 4px;
}
.zone.col {
  border-radius: 0 4px 4px 0;
}
.mark {
  position: absolute;
  top: -5px;
  bottom: -5px;
  width: 6px;
  border-radius: 3px;
  transform: translateX(-50%);
  /* the text colour, with a ring of the page's own: white on the dark theme, black on the light one */
  background: currentcolor;
  box-shadow: 0 0 0 2px var(--signals-surface);
}
.compact .bar {
  height: 6px;
  margin: 0;
}
.compact .mark {
  top: -4px;
  bottom: -4px;
  width: 4px;
}
</style>
