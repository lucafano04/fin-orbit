<template>
  <!-- a sky made of toy bricks, like the pictures of the insurance area: day on the light theme, night on the dark one -->
  <div class="sky"><slot /></div>
</template>

<style scoped>
.sky {
  color: #0f172a;
  background:
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='28' height='28'%3E%3Ccircle cx='14' cy='15.5' r='8.5' fill='%230f172a' fill-opacity='.07'/%3E%3Ccircle cx='14' cy='14' r='8.5' fill='%23fff' fill-opacity='.3'/%3E%3C/svg%3E"),
    linear-gradient(180deg, #a9d3f2 0%, #d6eafa 55%, #fbeccb 100%);
}
body.body--dark .sky {
  color: #f8fafc;
  background:
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='532' height='420'%3E%3Cg fill='%23f2cd37'%3E%3Ccircle cx='42' cy='70' r='4'/%3E%3Ccircle cx='294' cy='42' r='6'/%3E%3Ccircle cx='462' cy='182' r='4'/%3E%3Ccircle cx='154' cy='266' r='6'/%3E%3Ccircle cx='350' cy='350' r='4'/%3E%3C/g%3E%3Cg fill='%23e2e8f0'%3E%3Ccircle cx='182' cy='126' r='3'/%3E%3Ccircle cx='406' cy='98' r='3'/%3E%3Ccircle cx='70' cy='350' r='3'/%3E%3Ccircle cx='266' cy='210' r='3'/%3E%3Ccircle cx='490' cy='322' r='3'/%3E%3C/g%3E%3C/svg%3E"),
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='28' height='28'%3E%3Ccircle cx='14' cy='15.5' r='8.5' fill='%23000' fill-opacity='.28'/%3E%3Ccircle cx='14' cy='14' r='8.5' fill='%2394a3b8' fill-opacity='.09'/%3E%3C/svg%3E"),
    linear-gradient(180deg, #071022 0%, #0c2038 60%, #17395a 100%);
}
</style>
