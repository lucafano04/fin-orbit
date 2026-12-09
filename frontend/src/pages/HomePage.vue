<template>
  <!-- the screen split in two: side by side, one above the other on a phone -->
  <q-page class="row q-col-gutter-md q-pa-md">
    <div v-for="area in areas" :key="area.to" class="col-12 col-sm-6 column">
      <!-- the text keeps the page's own colour: blue text on the dark theme is hard to read -->
      <q-btn :to="area.to" outline stack no-caps class="col q-pa-lg">
        <q-icon :name="area.icon" size="4rem" color="primary" />
        <div class="text-h4 q-my-md">{{ area.label }}</div>
        <div class="text-subtitle1">{{ area.text }}</div>
      </q-btn>
    </div>
  </q-page>
</template>

<script setup lang="ts">
import { areas } from './home-areas'
</script>
