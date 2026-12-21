<script setup lang="ts">
const data = [['Seed 1', 4263], ['Seed 3', 3022], ['Seed 6', 1164], ['Seed 12', 3341]] as const
</script>

<template>
  <div class="chart" role="img" aria-label="Simulated time to portal in seconds: seed 1 4263, seed 3 3022, seed 6 1164, seed 12 3341">
    <template v-for="([name, s], i) in data" :key="name">
      <span>{{ name }}</span>
      <div class="track">
        <div class="bar" :style="{ width: `${s / 4263 * 82}%`, animationDelay: `${i * .15}s` }" />
        <b><CountUp :to="s" /> s</b>
      </div>
    </template>
  </div>
</template>

<style scoped>
.chart { display: grid; grid-template-columns: auto 1fr; gap: 22px 14px; align-items: center; font-size: 15px; }
.track { display: flex; align-items: center; gap: 10px; border-left: 1px solid #4a565c; }
.bar { height: 38px; background: #1fa38a; border-radius: 0 4px 4px 0; transform-origin: left; animation: grow .9s cubic-bezier(.2, .7, .2, 1) backwards; }
@keyframes grow { from { transform: scaleX(0); } }
</style>
