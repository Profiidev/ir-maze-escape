<script setup lang="ts">
import { useNav } from '@slidev/client'

const { currentSlideNo, total } = useNav()
</script>

<!-- the e-puck drives along the bottom edge as the talk moves on -->
<template>
  <div class="progress">
    <div class="run">
      <svg viewBox="-17 -17 34 34" :style="{ left: `${(currentSlideNo - 1) / Math.max(1, total - 1) * 100}%` }"><Epuck /></svg>
    </div>
    <span>{{ currentSlideNo }}</span>
  </div>
</template>

<style scoped>
.progress { position: absolute; inset: auto 40px 10px 56px; display: flex; align-items: center; gap: 22px; font-size: 11px; color: #9aa5aa; }
.run { position: relative; flex: 1; height: 1px; background: #3a454b; }
svg { position: absolute; top: -9px; width: 18px; margin-left: -9px; transition: left .7s ease-in-out; view-transition-name: progress; }
</style>
