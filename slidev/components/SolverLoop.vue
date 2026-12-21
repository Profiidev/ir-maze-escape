<script setup lang="ts">
// active: 1-5, 0 = whole loop
defineProps<{ active: number }>()

const steps = [
  ['Sense', 'probe 4 sides with 3 rays, store open sides of the cell'],
  ['Portal?', 'wall ahead: one camera frame, ≥ 20 beacon pixels: done'],
  ['Explore', 'unexplored opening here: take it, straight first (DFS)'],
  ['Backtrack', 'else BFS over the known map to the nearest open frontier'],
  ['Drive', 'same control law, straight runs without stopping'],
]
</script>

<template>
  <ol class="loop">
    <li v-for="([name, text], i) in steps" :key="name" :class="{ on: active === i + 1, off: active && active !== i + 1 }">
      <b><span>{{ i + 1 }}</span>{{ name }}</b>
      <small>{{ text }}</small>
    </li>
    <i v-if="active" class="marker" :style="{ transform: `translateX(calc(${active - 1} * (100% + 10px)))` }" />
  </ol>
</template>

<style scoped>
.loop { position: relative; display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin: 0; padding: 0; list-style: none; }
li { margin: 0; padding: 8px 11px; background: var(--card); border-radius: 6px; transition: opacity .4s; line-height: 1.3; }
li.off { opacity: .5; }
b { display: block; font-size: 15px; }
b span { color: var(--teal); margin-right: 7px; }
small { font-size: 11px; color: var(--muted); display: block; margin-top: 3px; }
.marker {
  position: absolute; inset: 0 auto 0 0; width: calc((100% - 40px) / 5);
  border: 2px solid var(--teal); border-radius: 6px; transition: transform .6s cubic-bezier(.6, 0, .2, 1);
}
</style>
