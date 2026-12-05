<template>
  <q-page class="column items-center q-pa-md text-center">
    <template v-if="user">
      <q-avatar size="96px" color="primary" text-color="white">
        <img v-if="user.avatar_url" :src="user.avatar_url" alt="" referrerpolicy="no-referrer">
        <span v-else>{{ Array.from(user.display_name)[0] }}</span>
      </q-avatar>
      <h1 class="text-h5 q-mb-none">{{ user.display_name }}</h1>
      <p class="text-subtitle1">{{ user.username ? `@${user.username}` : 'No username' }}</p>
      <p>Joined {{ new Date(user.created_at).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) }}</p>
      <q-btn outline color="primary" no-caps label="Sign out" @click="signOut" />
    </template>
  </q-page>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useSession } from '@/composables/useSession'

const router = useRouter()
const { user, logout } = useSession()

function signOut() {
  logout()
  void router.push('/')
}
</script>
