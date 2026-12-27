<template>
  <!-- the screen split in two: side by side, one above the other on a phone -->
  <q-page class="row q-col-gutter-md q-pa-md">
    <div v-for="area in areas" :key="area.to" class="col-12 col-sm-6 column">
      <q-btn
        :to="area.to"
        flat
        stack
        no-caps
        class="col q-pa-lg home-area-btn"
        :class="
          isAsteroidArea(area)
            ? [
                'home-area-btn--asteroid',
                isDark ? 'home-area-btn--dark text-white' : 'home-area-btn--light text-grey-10',
              ]
            : 'home-area-btn--investments'
        "
      >
        <SkyPanel v-if="!isAsteroidArea(area)" class="home-area-sky" aria-hidden="true">
          <ZodiacWheel class="home-area-wheel" label="" />
        </SkyPanel>
        <div class="home-area-text column items-center text-center" style="max-width: 460px">
          <q-icon
            :name="area.icon"
            size="4rem"
            :color="isDark ? 'blue-3' : 'blue-9'"
          />
          <div class="text-h4 q-my-md">{{ area.label }}</div>
          <div class="text-subtitle1">{{ area.text }}</div>
        </div>
      </q-btn>
    </div>
  </q-page>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useQuasar } from 'quasar'
import SkyPanel from '@/features/signals/components/SkyPanel.vue'
import ZodiacWheel from '@/features/signals/components/ZodiacWheel.vue'
import { areas } from './home-areas'

const $q = useQuasar()
const isDark = computed(() => $q.dark.isActive)

function isAsteroidArea(area: (typeof areas)[number]): boolean {
  // Modifica '/insurance' se in home-areas.ts la rotta del pulsante ha un altro path
  return area.to === '/insurance'
}
</script>

<style scoped>
.home-area-btn {
  border-radius: 8px;
  overflow: hidden;
}

.home-area-btn--asteroid {
  background-size: cover;
  background-repeat: no-repeat;
  /* Centra la sfera dell'asteroide lasciando visibile la scia in alto a destra */
  background-position: 45% center;
  transition: border-color 0.2s ease;
}

.home-area-btn--light {
  border: 1px solid rgba(15, 23, 42, 0.14);
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.70), rgba(255, 255, 255, 0.90)),
    url('/images/home-asteroid-day.webp');
}

.home-area-btn--light:hover {
  border-color: rgba(15, 23, 42, 0.28);
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.56), rgba(255, 255, 255, 0.56)),
    url('/images/home-asteroid-day.webp');
}

.home-area-btn--dark {
  border: 1px solid rgba(148, 163, 184, 0.30);
  background-image:
    linear-gradient(rgba(2, 6, 23, 0.68), rgba(2, 6, 23, 0.68)),
    url('/images/home-asteroid-night.webp');
}

.home-area-btn--dark:hover {
  border-color: rgba(148, 163, 184, 0.50);
  background-image:
    linear-gradient(rgba(2, 6, 23, 0.55), rgba(2, 6, 23, 0.70)),
    url('/images/home-asteroid-night.webp');
}

/* the zodiac wheel behind the text, under the same veil as the asteroid */
.home-area-btn--investments {
  border: 1px solid rgba(15, 23, 42, 0.14);
}

body.body--dark .home-area-btn--investments {
  border-color: rgba(148, 163, 184, 0.3);
}

.home-area-text {
  position: relative;
}

.home-area-sky {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.home-area-sky::after {
  content: '';
  position: absolute;
  inset: 0;
  background: rgba(255, 255, 255, 0.74);
  transition: background-color 0.2s ease;
}

.home-area-btn--investments:hover .home-area-sky::after {
  background: rgba(255, 255, 255, 0.64);
}

body.body--dark .home-area-sky::after {
  background: rgba(2, 6, 23, 0.68);
}

body.body--dark .home-area-btn--investments:hover .home-area-sky::after {
  background: rgba(2, 6, 23, 0.58);
}

.home-area-wheel {
  flex: none;
  /* wide enough for the text to stay inside the ring of the signs */
  width: min(118%, 680px);
}

.home-area-wheel :deep(.sun),
.home-area-wheel :deep(.line) {
  display: none;
}

@media (max-width: 599px) {
  .home-area-btn--investments,
  .home-area-btn--asteroid {
    min-height: 280px;
  }
}
</style>