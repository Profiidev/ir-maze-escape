<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{ kind: 'inside' | 'outside', step: number }>()

const inside = {
  walls: 'M205 330 V15 H15 M105 330 V115 H15',
  path: 'M155 312 V90 Q155 65 130 65 H28',
}
const outside = {
  walls: 'M15 330 V10 M115 330 V165 H235 M115 10 V65 H235',
  path: 'M65 312 V140 Q65 115 90 115 H215',
}
const d = computed(() => props.kind === 'inside' ? inside : outside)
// share of the path driven: the outside edge pauses where the side wall ends
const driven = computed(() => props.kind === 'inside'
  ? (props.step >= 1 ? 100 : 0)
  : props.step >= 3 ? 100 : props.step >= 2 ? 44 : 0)
</script>

<template>
  <svg :viewBox="`0 0 ${kind === 'inside' ? 220 : 240} 340`">
    <path :d="d.walls" class="wall" />
    <path :d="d.path" class="route" pathLength="100" :style="{ strokeDashoffset: 100 - driven }" />
    <g v-if="kind === 'inside'" class="hint" :class="{ on: step >= 1 }">
      <path d="M155 62 V20" stroke="#e0aa45" stroke-width="2.5" />
      <path d="M150 27 L155 18 L160 27" fill="none" stroke="#e0aa45" stroke-width="2.5" />
    </g>
    <g v-else class="hint" :class="{ on: step >= 2 }">
      <path d="M65 135 V12" stroke="#e5776a" stroke-width="2.5" stroke-dasharray="5 5" />
      <text x="75" y="46" style="fill:#e5776a;font-size:30px;font-weight:700">?</text>
    </g>
    <Epuck class="bot" :style="{ offsetPath: `path('${d.path}')`, offsetDistance: `${driven}%` }" />
  </svg>
</template>

<style scoped>
.wall { fill: none; stroke: #c9d2d0; stroke-width: 7; stroke-linejoin: round; stroke-linecap: round; }
.route { fill: none; stroke: #3cc9ac; stroke-width: 3; stroke-dasharray: 100; transition: stroke-dashoffset 1.8s ease-in-out; }
.bot { offset-rotate: auto; transition: offset-distance 1.8s ease-in-out; }
.hint { opacity: 0; transition: opacity .4s .3s; }
.hint.on { opacity: 1; }
</style>
