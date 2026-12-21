<script setup lang="ts">
// step 1: the raw 340° error turns the long way; step 2: the wrapped -20° error turns the short way
defineProps<{ step: number }>()
</script>

<template>
  <svg viewBox="-195 -115 330 230">
    <circle r="90" fill="none" stroke="#4a565c" stroke-width="2" />
    <path d="M0 0 H90" stroke="#4a565c" stroke-width="2" stroke-dasharray="4 4" />
    <path d="M0 0 L-88.6 -15.6" stroke="#8cc257" stroke-width="3" />
    <path d="M0 0 L-88.6 15.6" stroke="#e0aa45" stroke-width="3" />
    <path v-if="step >= 1" d="M-61 -10.8 A62 62 0 1 1 -61 10.8" pathLength="100" class="arc" :class="{ dim: step >= 2 }" stroke="#e5776a" />
    <path v-if="step >= 2" d="M-103.4 -18.2 A105 105 0 0 0 -103.4 18.2" pathLength="100" class="arc short" stroke="#3cc9ac" />
    <text x="96" y="4">0°</text>
    <text x="-96" y="-28" text-anchor="end" fill="#8cc257">ψ = 170°</text>
    <text x="-90" y="42" text-anchor="end" fill="#e0aa45">ψ_ref = −170°</text>
    <text v-if="step >= 1" x="0" y="-72" text-anchor="middle" style="fill:#e5776a">340°</text>
    <text v-if="step >= 2" x="-112" y="4" text-anchor="end" style="fill:#3cc9ac">−20°</text>
    <g :key="step" :class="['robot', step === 1 ? 'long' : step >= 2 ? 'short' : '']"><Epuck /></g>
  </svg>
</template>

<style scoped>
text { fill: #eef1ee; font-size: 13px; }
text[fill="#8cc257"] { fill: #8cc257; } text[fill="#e0aa45"] { fill: #e0aa45; }
.arc { fill: none; stroke-width: 4; stroke-dasharray: 100; animation: draw 2s ease-in-out; transition: opacity .5s; }
.arc.dim { opacity: .3; }
.arc.short { animation-duration: .6s; }
@keyframes draw { from { stroke-dashoffset: 100; } to { stroke-dashoffset: 0; } }
.robot { transform: rotate(-170deg) scale(1.5); }
.robot.long { animation: long 2s ease-in-out forwards; }
.robot.short { animation: short .6s ease-in-out forwards; }
@keyframes long { from { transform: rotate(-170deg) scale(1.5); } to { transform: rotate(170deg) scale(1.5); } }
@keyframes short { from { transform: rotate(-170deg) scale(1.5); } to { transform: rotate(-190deg) scale(1.5); } }
</style>
