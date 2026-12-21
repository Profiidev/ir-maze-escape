<script setup lang="ts">
// Top view, driving direction up.
// rays=3 (slide 5): step 1 sensors, 2 IMU, 3 encoder, 4 drive.
// rays=12 (slide 10): step 1 splits each ray into three, step 2 marks open and closed sides.
defineProps<{ rays: 3 | 12, step: number }>()

const offsets = [-13, 0, 13]
const sides = [
  { rot: 0, len: [58, 58, 58], open: false },
  { rot: 90, len: [122, 122, 70], open: false }, // one ray hits a post: the side counts as closed
  { rot: 180, len: [122, 122, 122], open: true },
  { rot: 270, len: [122, 122, 122], open: true },
]
</script>

<template>
  <svg v-if="rays === 3" viewBox="-160 -150 320 250">
    <g class="part" :class="{ on: step >= 1, now: step === 1 }">
      <path d="M0 -30 V-125" class="ray" />
      <path d="M30 0 H135" class="ray" />
      <path d="M-30 0 H-135" class="ray v2" />
      <text x="10" y="-108">front</text><text x="10" y="-94" class="id">sensor(1)</text>
      <text x="82" y="20">right −90°</text><text x="82" y="34" class="id">sensor</text>
      <text x="-150" y="20">left +90°</text><text x="-150" y="34" class="id">Variant 2 only</text>
    </g>
    <g class="part" :class="{ on: step >= 2, now: step === 2 }">
      <path d="M-34 -34 A48 48 0 0 1 34 -34" fill="none" stroke="#e0aa45" stroke-width="3" />
      <path d="M-34 -34 l11 -2 m-11 2 l1 -11" stroke="#e0aa45" stroke-width="3" />
      <text x="-62" y="-46" style="fill:#e0aa45">IMU ψ</text>
    </g>
    <g class="part" :class="{ on: step >= 3, now: step === 3 }">
      <circle cx="-31" cy="0" r="13" fill="none" stroke="#e0aa45" stroke-width="2.5" stroke-dasharray="4 3" class="spin" />
      <text x="-84" y="-14" style="fill:#e0aa45">encoder</text>
    </g>
    <g class="part" :class="{ on: step >= 4, now: step === 4 }">
      <path d="M-31 45 V72 M31 45 V72" stroke="#8cc257" stroke-width="3" />
      <path d="M-37 52 L-31 43 L-25 52 M25 52 L31 43 L37 52" fill="none" stroke="#8cc257" stroke-width="3" />
      <text x="-10" y="64" style="fill:#8cc257">v, ω</text>
    </g>
    <g transform="scale(2.1) rotate(-90)"><Epuck /></g>
  </svg>

  <svg v-else viewBox="-140 -135 280 270">
    <path d="M-60 -62 H60" stroke="#c9d2d0" stroke-width="6" stroke-linecap="round" />
    <rect x="72" y="6" width="13" height="13" fill="#c9d2d0" />
    <g v-for="s in sides" :key="s.rot" :transform="`rotate(${s.rot})`">
      <path
        v-for="(o, i) in offsets" :key="i" :d="`M0 -20 V${-(s.len[i])}`" class="ray split"
        :class="{ bad: step >= 2 && s.len[i] < 80, good: step >= 2 && s.len[i] >= 80 }"
        :style="{ transform: `translateX(${step >= 1 ? o : 0}px)` }"
      />
    </g>
    <g class="verdict" :class="{ on: step >= 2 }">
      <text x="0" y="-78" text-anchor="middle" class="no">closed</text>
      <text x="108" y="40" text-anchor="middle" class="no">closed</text>
      <text x="-108" y="40" text-anchor="middle" class="yes">open</text>
      <text x="46" y="112" text-anchor="middle" class="yes">open</text>
    </g>
    <g transform="scale(1.7) rotate(-90)"><Epuck /></g>
  </svg>
</template>

<style scoped>
text { fill: #eef1ee; font-size: 12px; }
.id { fill: #9aa5aa; font-size: 10px; }
.ray { stroke: #3cc9ac; stroke-width: 2.5; fill: none; }
.ray.v2 { stroke-dasharray: 6 5; }
.part { opacity: 0; transition: opacity .5s; }
.part.on { opacity: .45; }
.part.now { opacity: 1; }
.spin { transform-box: fill-box; transform-origin: center; animation: spin 4s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
.split { transition: transform .8s ease, stroke .4s; }
.split.good { stroke: #8cc257; }
.split.bad { stroke: #e5776a; }
.verdict { opacity: 0; transition: opacity .5s .2s; font-weight: 700; }
.verdict.on { opacity: 1; }
.no { fill: #e5776a; } .yes { fill: #8cc257; }
</style>
