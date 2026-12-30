import 'vue-router' // needed to extend the types

declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean
    // entry of the menu, `account` = only in the user menu
    nav?: { label: string; icon: string; account?: boolean }
  }
}
