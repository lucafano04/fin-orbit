<template>
  <section class="q-py-lg">
    <div class="text-h5 text-weight-medium text-center q-mb-md">
      Our Partners
    </div>

    <q-carousel
      v-model="slide"
      animated
      infinite
      :autoplay="3500"
      transition-prev="slide-right"
      transition-next="slide-left"
      :arrows="false"
      :navigation="false"
      height="220px"
      class="bg-transparent"
    >
      <q-carousel-slide
        v-for="(group, idx) in partnerGroups"
        :key="idx"
        :name="idx"
        class="row items-center justify-evenly no-wrap q-gutter-x-lg q-px-md"
      >
        <div
          v-for="partner in group"
          :key="partner.name"
          class="flex flex-center q-pa-xs rounded-borders"
          :class="{ 'bg-white': partner.darkBgWhite && $q.dark.isActive }"
          style="width: 100%; max-width: 300px; height: 200px"
          >
          <q-img
            :src="partner.logo"
            :alt="partner.name"
            fit="contain"
            no-spinner
            :class="{ 'logo-invert-dark': partner.invertInDark && $q.dark.isActive }"
            style="width: 100%; height: 100%"
          >
            <template #error>
              <div class="absolute-full flex flex-center text-grey text-center text-caption">
                {{ partner.name }}
              </div>
            </template>
          </q-img>
        </div>
      </q-carousel-slide>
    </q-carousel>
  </section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useQuasar } from 'quasar'

interface PartnerItem {
  name: string
  logo: string
  invertInDark?: boolean
  darkBgWhite?: boolean
}

const $q = useQuasar()

const partners: PartnerItem[] = [
  { name: 'Trauma Team International', logo: '/partners/Trauma_Team.png' },
  { name: 'Los Santos Medical Center', logo: '/partners/LSMC-GTAV-Logo.png' },
  { name: 'Vault-Tec', logo: '/partners/Vault-Tec_Logo.svg' },
  { name: 'Umbrella Corporation', logo: '/partners/Umbrella_Corporation_Logo.png', darkBgWhite: true },
  { name: 'Weyland-Yutani Med', logo: '/partners/Weyland_Yutani_Corp_Logo.svg' },
  { name: 'Abstergo', logo: '/partners/Abstergo.svg', invertInDark: true },
  { name: 'ACME', logo: '/partners/Acme_(2026).svg' },
  { name: 'Aperture Laboratories', logo: '/partners/Aperture_Laboratories_Logo.svg', invertInDark: true },
  { name: 'BnL Buy n Large', logo: '/partners/BnL_logo.svg' },
  { name: 'Star Fleet', logo: '/partners/Starfleet_logo_circle_black.svg', invertInDark: true },
]

const itemsPerSlide = computed(() => {
  if ($q.screen.gt.md) return 3 // cambia a 4 se li vuoi più vicini
  if ($q.screen.gt.xs) return 2
  return 1
})

const partnerGroups = computed(() => {
  const size = itemsPerSlide.value
  const groups: PartnerItem[][] = []
  for (let i = 0; i < partners.length; i += size) {
    groups.push(partners.slice(i, i + size))
  }
  return groups
})

const slide = ref(0)

watch(partnerGroups, (groups) => {
  if (slide.value >= groups.length) {
    slide.value = 0
  }
})
</script>

<style scoped>
.logo-invert-dark {
  filter: brightness(0) invert(1);
}
</style>