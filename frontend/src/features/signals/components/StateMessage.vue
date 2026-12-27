<template>
  <!-- instead of the content: nothing to show, or a failure; the button that gets out of it goes in the slot -->
  <q-card flat bordered class="column items-center text-center q-pa-xl" style="gap: 16px">
    <q-icon :name="icon" size="40px" class="signals-accent" />
    <div class="text-subtitle1" style="max-width: 32rem">{{ text }}</div>
    <slot />
  </q-card>
</template>

<script setup lang="ts">
defineProps<{ icon: string; text: string }>()
</script>
