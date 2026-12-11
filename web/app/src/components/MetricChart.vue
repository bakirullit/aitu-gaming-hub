<template>
  <div class="metric-chart">
    <div class="chart-head">
      <span class="chart-title">{{ title }}</span>
      <span class="chart-value" :style="{ color }">{{ latestLabel }}</span>
    </div>
    <svg
      v-if="hasData"
      :viewBox="`0 0 ${W} ${H}`"
      preserveAspectRatio="none"
      class="chart-svg"
      @mousemove="onMove"
      @mouseleave="hoverIndex = null"
    >
      <line
        v-for="g in gridLines"
        :key="g.y"
        :x1="PAD_L" :x2="W - PAD_R" :y1="g.y" :y2="g.y"
        class="grid"
      />
      <line
        v-if="threshold !== null && thresholdY !== null"
        :x1="PAD_L" :x2="W - PAD_R" :y1="thresholdY" :y2="thresholdY"
        class="threshold"
      />
      <path :d="areaPath" :fill="color" fill-opacity="0.12" />
      <path :d="linePath" :stroke="color" fill="none" stroke-width="1.6" vector-effect="non-scaling-stroke" />
      <line
        v-if="hover"
        :x1="hover.x" :x2="hover.x" :y1="PAD_T" :y2="H - PAD_B"
        class="cursor"
      />
      <circle v-if="hover && hover.y !== null" :cx="hover.x" :cy="hover.y" r="3" :fill="color" />
    </svg>
    <div v-else class="chart-empty">Нет данных за период</div>
    <div v-if="hasData" class="chart-axis">
      <span>{{ axisMin }}</span>
      <span v-if="hover" class="hover-label">{{ hover.label }}: <b>{{ hover.valueLabel }}</b></span>
      <span>{{ axisMax }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  title: { type: String, required: true },
  points: { type: Array, default: () => [] }, // [{ t, value }]
  color: { type: String, default: '#22c55e' },
  unit: { type: String, default: '' },
  min: { type: Number, default: null },
  max: { type: Number, default: null },
  threshold: { type: Number, default: null },
  decimals: { type: Number, default: 1 },
})

const W = 600
const H = 160
const PAD_L = 4
const PAD_R = 4
const PAD_T = 8
const PAD_B = 8

const hoverIndex = ref(null)

const values = computed(() => props.points.map((p) => (p.value === null || p.value === undefined ? null : Number(p.value))))
const numeric = computed(() => values.value.filter((v) => v !== null))
const hasData = computed(() => numeric.value.length > 0)

const yMin = computed(() => (props.min !== null ? props.min : Math.min(...numeric.value, 0)))
const yMax = computed(() => {
  const dataMax = Math.max(...numeric.value, props.threshold ?? -Infinity)
  const top = props.max !== null ? Math.max(props.max, dataMax) : dataMax
  return top === yMin.value ? yMin.value + 1 : top
})

const x = (i) => {
  const n = props.points.length
  return n <= 1 ? W / 2 : PAD_L + (i / (n - 1)) * (W - PAD_L - PAD_R)
}
const y = (v) => PAD_T + (1 - (v - yMin.value) / (yMax.value - yMin.value)) * (H - PAD_T - PAD_B)

// Gaps (null values, e.g. server offline) break the line instead of being drawn as zero.
const segments = computed(() => {
  const segs = []
  let cur = []
  values.value.forEach((v, i) => {
    if (v === null) {
      if (cur.length) segs.push(cur)
      cur = []
    } else {
      cur.push([x(i), y(v)])
    }
  })
  if (cur.length) segs.push(cur)
  return segs
})

const linePath = computed(() =>
  segments.value
    .map((seg) => seg.map(([px, py], j) => `${j ? 'L' : 'M'}${px.toFixed(1)},${py.toFixed(1)}`).join(' '))
    .join(' ')
)

const areaPath = computed(() => {
  const base = y(yMin.value)
  return segments.value
    .map((seg) => {
      const first = seg[0]
      const last = seg[seg.length - 1]
      const line = seg.map(([px, py]) => `L${px.toFixed(1)},${py.toFixed(1)}`).join(' ')
      return `M${first[0].toFixed(1)},${base} ${line} L${last[0].toFixed(1)},${base} Z`
    })
    .join(' ')
})

const gridLines = computed(() => [0.25, 0.5, 0.75].map((f) => ({ y: PAD_T + f * (H - PAD_T - PAD_B) })))
const thresholdY = computed(() => (props.threshold === null || !hasData.value ? null : y(props.threshold)))

const fmt = (v) => (v === null || v === undefined ? '—' : `${Number(v).toFixed(props.decimals)}${props.unit}`)
const axisMin = computed(() => fmt(yMin.value))
const axisMax = computed(() => fmt(yMax.value))

const latestLabel = computed(() => {
  const last = [...values.value].reverse().find((v) => v !== null)
  return fmt(last ?? null)
})

const formatTime = (iso) =>
  new Date(iso).toLocaleString('ru-RU', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })

const hover = computed(() => {
  if (hoverIndex.value === null || !props.points[hoverIndex.value]) return null
  const i = hoverIndex.value
  const v = values.value[i]
  return {
    x: x(i),
    y: v === null ? null : y(v),
    label: formatTime(props.points[i].t),
    valueLabel: fmt(v),
  }
})

const onMove = (event) => {
  const rect = event.currentTarget.getBoundingClientRect()
  const rel = ((event.clientX - rect.left) / rect.width) * W
  const n = props.points.length
  if (!n) return
  const i = Math.round(((rel - PAD_L) / (W - PAD_L - PAD_R)) * (n - 1))
  hoverIndex.value = Math.min(n - 1, Math.max(0, i))
}
</script>

<style scoped>
.metric-chart {
  background: #12151B;
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 10px;
  padding: 0.85rem 1rem 0.6rem;
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.chart-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
}

.chart-title {
  font-size: 0.78rem;
  color: #94a3b8;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.chart-value {
  font-family: monospace;
  font-weight: 700;
  font-size: 1rem;
}

.chart-svg {
  width: 100%;
  height: 160px;
  cursor: crosshair;
}

.grid {
  stroke: rgba(255, 255, 255, 0.05);
  stroke-width: 1;
  vector-effect: non-scaling-stroke;
}

.threshold {
  stroke: #f59e0b;
  stroke-dasharray: 4 4;
  stroke-width: 1;
  vector-effect: non-scaling-stroke;
}

.cursor {
  stroke: rgba(255, 255, 255, 0.25);
  stroke-width: 1;
  vector-effect: non-scaling-stroke;
}

.chart-axis {
  display: flex;
  justify-content: space-between;
  font-size: 0.7rem;
  color: #64748b;
  font-family: monospace;
}

.hover-label {
  color: #cbd5e1;
}

.chart-empty {
  height: 160px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #64748b;
  font-size: 0.82rem;
}
</style>
