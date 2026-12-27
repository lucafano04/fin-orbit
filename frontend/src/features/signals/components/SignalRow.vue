<template>
  <!-- one company in a list: the whole row opens it, except the button in the `action` slot -->
  <q-item class="signal-row">
    <q-item-section v-if="rank" side class="signals-number signals-muted rank">{{ rank }}</q-item-section>
    <q-item-section avatar class="sign">
      <div class="disc flex flex-center">
        <SignGlyph v-if="signal" :sign="signal.sign" />
        <q-icon v-else name="question_mark" size="18px" />
      </div>
    </q-item-section>
    <q-item-section>
      <q-item-label class="text-subtitle1 text-weight-medium">
        <router-link class="open" :to="`/companies/${id}`">{{ name ?? id }}</router-link>
      </q-item-label>
      <q-item-label class="text-body2 signals-muted"><slot /></q-item-label>
    </q-item-section>
    <q-item-section v-if="marketCap" side class="gt-sm cap">
      <span class="signals-number text-body2">{{ marketCap }}</span>
      <span class="text-caption signals-muted">Market cap</span>
    </q-item-section>
    <template v-if="signal">
      <q-item-section side class="gt-xs score"><ScoreBar compact :score="signal.score" /></q-item-section>
      <q-item-section side class="verdict">
        <SignalBadge :value="signal.signal" />
        <span class="signals-number text-body2">{{ signal.score.toFixed(2) }}</span>
      </q-item-section>
    </template>
    <q-item-section side class="action"><slot name="action" /></q-item-section>
  </q-item>
</template>

<script setup lang="ts">
import type { SignalResult } from '../types/signal-result'
import ScoreBar from './ScoreBar.vue'
import SignalBadge from './SignalBadge.vue'
import SignGlyph from './SignGlyph.vue'

defineProps<{ id: string; name: string | null; signal: SignalResult | null; rank?: number; marketCap?: string }>()
</script>

<style scoped>
.signal-row {
  min-height: 72px;
  transition: background-color 0.15s ease;
}
.signal-row:hover {
  background: rgb(14 116 144 / 10%);
}
.open {
  color: inherit;
  text-decoration: none;
}
.open::after {
  content: '';
  position: absolute;
  inset: 0;
}
.open:focus-visible {
  outline: none;
}
.open:focus-visible::after {
  outline: 2px solid currentcolor;
  outline-offset: -3px;
}
.signal-row:hover .open {
  text-decoration: underline;
  text-underline-offset: 3px;
}
.rank {
  width: 28px;
  padding-right: 8px;
  align-items: flex-end;
}
.disc {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  color: var(--signals-accent);
  background: rgb(14 116 144 / 14%);
}
.cap,
.verdict {
  align-items: flex-end;
  color: inherit;
}
.score {
  width: 150px;
  color: inherit;
  align-items: stretch;
}
.verdict {
  gap: 2px;
  width: 72px;
}
/* above the link that covers the row */
.action {
  z-index: 1;
}
.action :deep(.q-btn) {
  min-width: 44px;
  min-height: 44px;
}
@media (max-width: 599px) {
  .signal-row {
    padding-inline: 8px;
  }
  .sign {
    min-width: 0;
    padding-right: 12px;
  }
  .verdict {
    width: auto;
    padding-left: 8px;
  }
  .action {
    padding-left: 4px;
  }
}
</style>
