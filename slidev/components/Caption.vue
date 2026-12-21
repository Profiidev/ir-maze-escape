<script setup lang="ts">
// One explanation per click; stays on the last one afterwards.
defineProps<{ step: number, notes: string[] }>()
</script>

<template>
  <div class="caption">
    <Transition name="cap" mode="out-in">
      <p :key="Math.min(step, notes.length - 1)" v-html="notes[Math.min(step, notes.length - 1)]" />
    </Transition>
  </div>
</template>

<style scoped>
p { margin: 0; line-height: 1.45; }
.cap-enter-active, .cap-leave-active { transition: opacity .2s, transform .2s; }
.cap-enter-from { opacity: 0; transform: translateY(6px); }
.cap-leave-to { opacity: 0; }
</style>
