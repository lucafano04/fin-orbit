<template>
  <svg class="wheel" viewBox="-200 -200 400 400" role="img" :aria-label="label">
    <circle class="shadow" cy="7" r="192" />
    <circle class="rim" r="192" />
    <g v-for="(sign, index) in SIGNS" :key="sign" :class="['plate', { odd: index % 2, active: sign === active }]">
      <path :d="wedge(index)" />
      <template v-for="turn in [-10.5, 10.5]" :key="turn">
        <circle class="stud-shadow" :cx="polar(166, middle(index) + turn).x" :cy="polar(166, middle(index) + turn).y + 1.5" r="6.5" />
        <circle class="stud" :cx="polar(166, middle(index) + turn).x" :cy="polar(166, middle(index) + turn).y" r="6.5" />
      </template>
      <SignGlyph :sign="sign" :x="polar(166, middle(index)).x - 13" :y="polar(166, middle(index)).y - 13" width="26" height="26" />
    </g>
    <circle class="disc" r="138" />
    <circle v-for="r in [114, 85, 58]" :key="r" class="line" :r="r" />
    <line v-for="(sign, index) in SIGNS" :key="sign" class="line" v-bind="spoke(index)" />
    <g class="sun">
      <circle class="stud-shadow" cy="3" r="26" />
      <circle r="26" />
      <circle class="stud" r="15" />
    </g>
    <g class="tiles">
      <g v-for="tile in tiles" :key="tile.id" :class="`signal-${tile.signal}`" :transform="`translate(${tile.x} ${tile.y})`">
        <title>{{ tile.title }}</title>
        <circle class="stud-shadow" cy="2.5" :r="TILE" />
        <circle class="tile" :r="TILE" />
        <text v-if="tile.label" dy=".36em">{{ tile.label }}</text>
      </g>
    </g>
  </svg>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { middle, place, polar, SIGNS, TILE, type Marker } from '../zodiac'
import SignGlyph from './SignGlyph.vue'

const props = withDefaults(defineProps<{ label: string; markers?: Marker[]; active?: string }>(), { markers: () => [], active: '' })

const tiles = computed(() => place(props.markers))

function wedge(index: number): string {
  const at = (radius: number, turn: number) => {
    const { x, y } = polar(radius, middle(index) + turn)
    return `${x.toFixed(2)} ${y.toFixed(2)}`
  }
  return `M${at(190, -14.7)}A190 190 0 0 1 ${at(190, 14.7)}L${at(142, 14.7)}A142 142 0 0 0 ${at(142, -14.7)}Z`
}

function spoke(index: number) {
  const from = polar(32, middle(index) + 15)
  const to = polar(138, middle(index) + 15)
  return { x1: from.x, y1: from.y, x2: to.x, y2: to.y }
}
</script>

<style scoped>
.wheel {
  --rim: #a87f3c;
  --plate: #f7e8c6;
  --plate-odd: #ecd5a2;
  --ink: #5b3a00;
  --disc: #fffaf0;
  --line: rgb(91 58 0 / 20%);
  display: block;
  width: 100%;
  height: auto;
  overflow: visible;
}
body.body--dark .wheel {
  --rim: #050b17;
  --plate: #1b3f63;
  --plate-odd: #14314f;
  --ink: #f2cd37;
  --disc: #0b1a2e;
  --line: rgb(148 163 184 / 24%);
}
.shadow {
  fill: rgb(2 6 23 / 28%);
}
.rim {
  fill: var(--rim);
}
.plate {
  color: var(--ink);
  fill: var(--plate);
}
.plate.odd {
  fill: var(--plate-odd);
}
body .plate.active {
  color: #1f2937;
  fill: #f2cd37;
}
.stud {
  fill: rgb(255 255 255 / 22%);
}
.stud-shadow {
  fill: rgb(2 6 23 / 28%);
}
.disc {
  fill: var(--disc);
}
.line {
  fill: none;
  stroke: var(--line);
}
.sun {
  fill: #f2cd37;
}
.tile {
  fill: var(--signal);
}
.tiles text {
  fill: var(--on-signal);
  font-size: 14px;
  font-weight: 700;
  text-anchor: middle;
}
/* the companies swing into their signs once, when the ranking arrives */
@media (prefers-reduced-motion: no-preference) {
  .tiles {
    animation: settle 0.9s cubic-bezier(0.16, 1, 0.3, 1);
  }
  @keyframes settle {
    from {
      transform: rotate(40deg);
    }
  }
}
</style>
