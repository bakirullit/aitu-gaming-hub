<template>
  <svg class="signal-arcs" viewBox="0 0 600 600" aria-hidden="true" focusable="false">
    <g fill="none" stroke-linecap="round">
      <circle
        v-for="(ring, i) in rings"
        :key="i"
        cx="300"
        cy="300"
        :r="ring.r"
        :stroke-width="ring.w"
        :stroke-dasharray="ring.dash"
        :class="['ring', `ring-${i}`]"
      />
    </g>
    <circle cx="300" cy="300" r="34" class="core" />
  </svg>
</template>

<script setup>
// Concentric dashed rings taken from the AITU Gaming logo mark.
const rings = [
  { r: 80, w: 14, dash: '22 18' },
  { r: 125, w: 14, dash: '46 22 12 22' },
  { r: 172, w: 14, dash: '80 26 18 26' },
  { r: 220, w: 14, dash: '120 30 26 30' },
  { r: 268, w: 14, dash: '160 34 40 34' },
]
</script>

<style scoped>
.signal-arcs {
  display: block;
  width: 100%;
  height: 100%;
}

.ring {
  stroke: currentColor;
  transform-origin: 300px 300px;
}

.ring-1,
.ring-3 {
  animation: spin-rev 160s linear infinite;
}

.ring-0,
.ring-2,
.ring-4 {
  animation: spin 220s linear infinite;
}

.core {
  fill: currentColor;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@keyframes spin-rev {
  to { transform: rotate(-360deg); }
}
</style>
