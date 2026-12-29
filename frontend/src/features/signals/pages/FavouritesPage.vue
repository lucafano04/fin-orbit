<template>
  <q-page class="q-pa-md">
    <div class="q-mx-auto" style="max-width: 1020px">
      <div class="row items-center justify-between q-gutter-y-sm q-mb-lg">
        <div>
          <h1 class="text-h4 text-weight-bold q-my-none">Favourites</h1>
          <div class="text-body2 signals-muted q-mt-xs">The companies you follow, with today's signals</div>
        </div>
        <q-btn unelevated no-caps color="primary" icon="leaderboard" label="Top companies" to="/companies" />
      </div>

      <q-form class="row no-wrap items-start q-gutter-x-sm q-mb-md" style="max-width: 460px" @submit="addById">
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
        <q-btn type="submit" outline no-caps class="signals-accent" icon="add" label="Add" style="height: 40px" :loading="adding" />
      </q-form>

      <StateMessage v-if="error" class="q-mb-md" icon="cloud_off" :text="error.message" role="alert">
        <q-btn unelevated no-caps color="primary" icon="refresh" label="Retry" @click="refresh" />
      </StateMessage>

      <q-card v-if="loading && !loaded" flat bordered role="status">
        <div class="q-pa-md text-body2 signals-muted">Computing today's signals for your favourites can take a while.</div>
        <q-linear-progress indeterminate aria-hidden="true" />
        <div v-for="n in 3" :key="n" class="row items-center no-wrap q-pa-md" aria-hidden="true">
          <q-skeleton type="QAvatar" size="40px" class="q-mr-md" />
          <q-skeleton type="text" width="35%" />
        </div>
      </q-card>

      <template v-else-if="loaded">
        <!-- a later load: the list stays on screen -->
        <q-linear-progress v-if="loading" indeterminate aria-label="Updating" />
        <StateMessage v-if="!items.length" icon="star_border" text="No favourites yet. Star a company from the ranking, or add one by its Wikidata ID.">
          <q-btn outline no-caps class="signals-accent" label="See the ranking" icon-right="arrow_forward" to="/companies" />
        </StateMessage>
        <q-list v-else bordered separator class="rounded-borders">
          <SignalRow v-for="item in items" :id="item.company_id" :key="item.company_id" :name="item.company_name" :signal="item.signal">
            <span v-if="item.signal" class="text-capitalize">{{ item.signal.sign }}</span>
            <template v-else-if="item.unavailable_reason">{{ REASONS[item.unavailable_reason] }}</template>
            <template #action>
              <q-btn
                flat
                round
                icon="delete"
                :disable="changing(item.company_id)"
                :aria-label="`Remove ${item.company_name ?? item.company_id} from favourites`"
                @click="drop(item.company_id)"
              />
            </template>
          </SignalRow>
        </q-list>
      </template>
    </div>
  </q-page>
</template>

<script setup lang="ts">
import { useQuasar } from 'quasar'
import { ref } from 'vue'
import { ApiError } from '@/boot/api'
import { COMPANY_ID } from '../api'
import SignalRow from '../components/SignalRow.vue'
import StateMessage from '../components/StateMessage.vue'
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
