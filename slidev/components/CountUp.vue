<script setup lang="ts">
import { onSlideEnter } from '@slidev/client'
import { ref } from 'vue'

const props = defineProps<{ to: number }>()
const n = ref(props.to) // final value by default, so exports are right

onSlideEnter(() => {
  const t0 = performance.now()
  const frame = (t: number) => {
    const p = Math.min(1, Math.max(0, (t - t0) / 1000))
    n.value = Math.round(props.to * (1 - (1 - p) ** 3))
    if (p < 1)
      requestAnimationFrame(frame)
  }
  requestAnimationFrame(frame)
})
</script>

<template><span style="font-variant-numeric: tabular-nums">{{ n }}</span></template>
