<template>
  <q-layout view="hHh lpR fFf">
    <q-header elevated>
      <q-toolbar>
        <q-btn class="lt-md" flat dense round icon="menu" aria-label="Menu" @click="drawer = !drawer" />
        <q-toolbar-title shrink>
          <router-link to="/" class="text-white" style="text-decoration: none">Fin Orbit</router-link>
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

    <q-footer>
      <div class="q-pa-sm text-center text-caption">
        Entertainment only: fictional signals derived from horoscopes, not financial advice.
      </div>
    </q-footer>
  </q-layout>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useSession } from '@/composables/useSession'
import { loginLocation } from '@/router/redirect'
import { navItems } from '@/router/routes'

const route = useRoute()
const router = useRouter()
const { user, logout } = useSession()
const drawer = ref(false)
const mainItems = navItems.filter((item) => !item.account)
const accountItems = navItems.filter((item) => item.account)

function signOut() {
  logout()
  void router.push('/')
}
</script>
