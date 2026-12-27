import 'vue-router' // without it the block below would replace the types of vue-router instead of extending them

// What a page can declare in its route
declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean // who is not signed in is sent to /login, and back afterwards
    // puts the page in the menu; with `account`, in the account menu that only a signed-in user has
    nav?: { label: string; icon: string; account?: boolean }
  }
}
