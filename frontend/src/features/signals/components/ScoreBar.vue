<template>
  <!-- the three zones are the signals, the mark is this score; the words below say the same without colour -->
  <div role="img" :aria-label="`Score ${score.toFixed(2)} on a scale from -1 to +1. ${LEGEND}.`">
    <div class="bar">
      <div class="bg-negative" :style="{ width: `${percent(SELL_AT)}%` }" />
      <div class="bg-grey-6" :style="{ width: `${percent(BUY_AT) - percent(SELL_AT)}%` }" />
      <div class="col bg-green-9" />
      <div class="zero" />
      <div class="mark" :style="{ left: `${percent(score)}%` }" />
    </div>
    <div class="row justify-between text-caption"><span>-1</span><span>0</span><span>+1</span></div>
    <div class="text-caption text-center">{{ LEGEND }}</div>
  </div>
</template>

<script setup lang="ts">
import { BUY_AT, percent, SELL_AT } from '../score-scale'

defineProps<{ score: number }>()

const LEGEND = `Sell up to ${SELL_AT} · Hold between ${SELL_AT} and ${BUY_AT} · Buy from ${BUY_AT}`
</script>

<style scoped>
.bar {
  position: relative;
  display: flex;
  height: 12px;
  margin: 4px 0;
}
.zero {
  position: absolute;
  top: 0;
  bottom: 0;
  left: 50%;
  width: 1px;
  /* faint: it must not pass for the score */
  background: rgb(255 255 255 / 50%);
}
.mark {
  position: absolute;
  top: -4px;
  bottom: -4px;
  width: 4px;
  transform: translateX(-50%);
  /* the text colour: white on the dark theme, black on the light one */
  background: currentcolor;
  box-shadow: 0 0 0 1px #888;
}
</style>
