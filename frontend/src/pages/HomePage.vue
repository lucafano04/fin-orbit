<template>
  <!-- the screen split in two: side by side, one above the other on a phone -->
  <q-page class="row q-col-gutter-md q-pa-md">
    <div v-for="area in areas" :key="area.to" class="col-12 col-sm-6 column">
      <q-btn
        :to="area.to"
        :outline="!isAsteroidArea(area)"
        :flat="isAsteroidArea(area)"
        stack
        no-caps
        class="col q-pa-lg home-area-btn"
        :class="
          isAsteroidArea(area)
            ? [
                'home-area-btn--asteroid',
                isDark ? 'home-area-btn--dark text-white' : 'home-area-btn--light text-grey-10',
              ]
            : ''
        "
      >
        <div class="column items-center text-center" style="max-width: 460px">
          <q-icon
            :name="area.icon"
            size="4rem"
            :color="isAsteroidArea(area) ? (isDark ? 'blue-3' : 'blue-9') : 'primary'"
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
    linear-gradient(rgba(255, 255, 255, 0.70), rgba(255, 255, 255, 0.70)),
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
    linear-gradient(rgba(2, 6, 23, 0.55), rgba(2, 6, 23, 0.55)),
    url('/images/home-asteroid-night.webp');
}

@media (max-width: 599px) {
  .home-area-btn--asteroid {
    min-height: 280px;
  }
}
</style>