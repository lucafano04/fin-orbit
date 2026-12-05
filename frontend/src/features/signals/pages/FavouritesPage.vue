<template>
  <q-page padding class="q-mx-auto" style="max-width: 50rem">
    <h1 class="text-h5 q-mt-none">Favourites</h1>

    <q-form class="row no-wrap items-start q-gutter-x-sm q-mb-sm" @submit="addById">
      <q-input
        v-model="typed"
        class="col"
        dense
        outlined
        label="Add by Wikidata ID"
        hint="For example Q312"
        :error="problem !== ''"
        :error-message="problem"
        @update:model-value="problem = ''"
      />
      <q-btn type="submit" color="primary" label="Add" :loading="adding" />
    </q-form>

    <div v-if="error" class="column items-center q-pa-md text-center" role="alert">
      <p>{{ error.message }}</p>
      <q-btn color="primary" label="Retry" @click="refresh" />
    </div>

    <div v-if="loading && !loaded" class="column items-center q-pa-lg text-center" role="status">
      <q-spinner size="3rem" color="primary" />
      <p class="q-mt-md">Computing today's signals for your favourites can take a while.</p>
    </div>

    <template v-else-if="loaded">
      <!-- a later load: the list stays on screen -->
      <q-linear-progress v-if="loading" indeterminate aria-label="Updating" />
      <p v-if="!items.length">No favourites yet. Star a company from the ranking, or add one by its Wikidata ID.</p>
      <q-list v-else bordered separator>
        <q-item v-for="item in items" :key="item.company_id">
          <q-item-section>
            <q-item-label>
              <router-link :to="`/companies/${item.company_id}`" style="color: inherit">{{ item.company_name ?? item.company_id }}</router-link>
            </q-item-label>
            <q-item-label v-if="item.signal" caption class="text-capitalize">{{ item.signal.sign }}</q-item-label>
            <q-item-label v-else-if="item.unavailable_reason" caption>{{ REASONS[item.unavailable_reason] }}</q-item-label>
          </q-item-section>
          <q-item-section v-if="item.signal" side class="items-end">
            <SignalBadge :value="item.signal.signal" />
            <q-item-label caption>{{ item.signal.score.toFixed(2) }}</q-item-label>
          </q-item-section>
          <q-item-section side>
            <q-btn
              flat
              round
              dense
              icon="delete"
              :disable="changing(item.company_id)"
              :aria-label="`Remove ${item.company_name ?? item.company_id} from favourites`"
              @click="drop(item.company_id)"
            />
          </q-item-section>
        </q-item>
      </q-list>
    </template>
  </q-page>
</template>

<script setup lang="ts">
import { useQuasar } from 'quasar'
import { ref } from 'vue'
import { ApiError } from '@/boot/api'
import { COMPANY_ID } from '../api'
import SignalBadge from '../components/SignalBadge.vue'
import { useFavourites } from '../composables/useFavourites'
import { LIMIT_REACHED, REASONS } from '../reasons'

const $q = useQuasar()
const { items, loaded, loading, error, has, changing, load, add, remove } = useFavourites()

// every visit asks again: yesterday's signals must not stay on screen
const refresh = () => void load({ force: true })
refresh()

const typed = ref('')
const problem = ref('')
const adding = ref(false)

async function addById(): Promise<void> {
  if (adding.value) return
  const id = typed.value.trim().toUpperCase()
  if (!COMPANY_ID.test(id)) {
    problem.value = 'Use a Wikidata ID such as Q312'
    return
  }
  if (changing(id)) return // being saved or removed right now: the text stays, to press Add again
  if (has(id)) {
    problem.value = 'Already in your favourites'
    return
  }
  problem.value = ''
  adding.value = true
  try {
    await add(id)
    typed.value = ''
    refresh() // for its name and today's signal
  } catch (cause) {
    const failure = cause as ApiError
    if (failure.status === 404) problem.value = REASONS.company_not_found
    else problem.value = failure.status === 409 ? LIMIT_REACHED : failure.message
  } finally {
    adding.value = false
  }
}

async function drop(id: string): Promise<void> {
  try {
    await remove(id)
  } catch (cause) {
    $q.notify({ type: 'negative', message: (cause as ApiError).message })
  }
}
</script>
