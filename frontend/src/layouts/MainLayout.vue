<template>
  <q-layout view="hHh lpR fFf">
    <q-header
      class="app-header"
      :class="isDark ? 'app-header--dark' : 'app-header--light'"
      elevated>
      <q-toolbar>
        <q-btn class="lt-md" flat dense round icon="menu" aria-label="Menu" @click="drawer = !drawer" />
        <q-toolbar-title shrink>
          <router-link to="/" class="brand-link text-weight-medium" style="text-decoration: none">Fin Orbit</router-link>
        </q-toolbar-title>
        <nav class="gt-sm q-ml-md">
          <q-btn v-for="item in mainItems" :key="item.path" flat no-caps :to="item.path" :icon="item.icon" :label="item.label" />
        </nav>
        <q-space />
        <q-btn v-if="!user" flat no-caps icon="login" label="Sign in" :to="loginLocation(route.fullPath)" />
        <q-btn-dropdown v-else flat no-caps no-wrap icon="account_circle" aria-label="Account">
          <q-list>
            <q-item-label header>{{ user.display_name }}</q-item-label>
            <q-item v-close-popup clickable to="/profile">
              <q-item-section>Profile</q-item-section>
            </q-item>
            <q-item v-for="item in accountItems" :key="item.path" v-close-popup clickable :to="item.path">
              <q-item-section>{{ item.label }}</q-item-section>
            </q-item>
            <q-item v-close-popup clickable @click="signOut">
              <q-item-section>Sign out</q-item-section>
            </q-item>
          </q-list>
        </q-btn-dropdown>
      </q-toolbar>
    </q-header>

    <q-drawer v-model="drawer" bordered behavior="mobile">
      <q-list>
        <q-item v-for="item in mainItems" :key="item.path" clickable exact :to="item.path">
          <q-item-section avatar><q-icon :name="item.icon" /></q-item-section>
          <q-item-section>{{ item.label }}</q-item-section>
        </q-item>
      </q-list>
    </q-drawer>

    <q-page-container>
      <router-view />
    </q-page-container>

    <q-footer
      v-if="!isInsuranceRoute"
      class="app-footer"
      :class="isDark ? 'app-header--dark' : 'app-header--light'"
    >
      <div class="q-pa-sm text-center text-caption">
        Entertainment only: fictional signals derived from horoscopes, not financial advice.
      </div>
    </q-footer>
  </q-layout>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { useSession } from '@/composables/useSession'
import { loginLocation } from '@/router/redirect'
import { navItems } from '@/router/routes'

const $q = useQuasar()
const route = useRoute()
const router = useRouter()
const { user, logout } = useSession()
const drawer = ref(false)
const mainItems = navItems.filter((item) => !item.account)
const accountItems = navItems.filter((item) => item.account)
const isDark = computed(() => $q.dark.isActive)
const isInsuranceRoute = computed(() => route.path.startsWith('/insurance'))

function signOut() {
  logout()
  void router.push('/')
}
</script>

<style scoped>
.app-header {
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  transition: background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease;
}

.app-header--dark {
  background-color: rgba(11, 17, 32, 0.85);
  color: #f8fafc;
  border-bottom: 1px solid rgba(148, 163, 184, 0.16);
}

.app-header--light {
  background-color: rgba(255, 255, 255, 0.88);
  color: #0f172a;
  border-bottom: 1px solid rgba(15, 23, 42, 0.08);
}

.app-footer {
  border-top: 1px solid rgba(148, 163, 184, 0.24);
  border-bottom: 0;
}

.app-header--dark.app-footer {
  background-color: #0b1120;
}

.app-header--light.app-footer {
  background-color: #ffffff;
}

.brand-link {
  color: inherit;
  text-decoration: none;
}

/* Mark the active section in the toolbar, excluding the brand link */
.app-header--dark .router-link-active:not(.brand-link),
.app-header--dark .q-router-link--active:not(.brand-link) {
  color: #38bdf8;
}

.app-header--light .router-link-active:not(.brand-link),
.app-header--light .q-router-link--active:not(.brand-link) {
  color: #1d4ed8;
}
</style>
