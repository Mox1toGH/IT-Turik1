<template>
  <div v-if="points.length" class="chart-wrap">
    <svg
      viewBox="0 0 360 230"
      role="img"
      aria-label="Evaluation scores over time"
      preserveAspectRatio="xMidYMid meet"
    >
      <g v-for="tick in yTicks" :key="tick.value">
        <line class="grid-line" :x1="left" :y1="tick.y" :x2="right" :y2="tick.y" />
        <text class="axis-label" :x="left - 8" :y="tick.y + 4" text-anchor="end">
          {{ tick.value.toFixed(tick.value % 1 ? 1 : 0) }}
        </text>
      </g>
      <line class="axis-line" :x1="left" :y1="top" :x2="left" :y2="bottom" />
      <line class="axis-line" :x1="left" :y1="bottom" :x2="right" :y2="bottom" />
      <polygon v-if="plottedPoints.length > 1" class="score-area" :points="areaPoints" />
      <polyline v-if="plottedPoints.length > 1" class="score-line" :points="linePoints" />
      <circle
        v-for="(point, index) in plottedPoints"
        :key="`${point.label}-${index}`"
        class="score-point"
        :cx="point.x"
        :cy="point.y"
        :r="hovered === index ? 5 : 3.5"
        @mouseenter="hovered = index"
        @mouseleave="hovered = null"
        @click="$emit('select', point.label)"
      >
        <title>{{ point.label }}: {{ point.value.toFixed(2) }} points</title>
      </circle>
      <g v-for="point in dateTicks" :key="`date-${point.index}`">
        <line class="axis-line" :x1="point.x" :y1="bottom" :x2="point.x" :y2="bottom + 4" />
        <text class="axis-label" :x="point.x" :y="bottom + 16" text-anchor="middle">
          {{ point.shortLabel }}
        </text>
      </g>
      <text v-if="hoveredPoint" class="point-value" :x="hoveredPoint.x" :y="hoveredPoint.y - 12" text-anchor="middle">
        {{ hoveredPoint.value.toFixed(2) }}
      </text>
      <text class="axis-title" :x="(left + right) / 2" y="225" text-anchor="middle">Date</text>
      <text class="axis-title" x="12" y="105" text-anchor="middle" transform="rotate(-90 12 105)">
        Score
      </text>
    </svg>
  </div>
  <p v-else class="stats-empty">No evaluations yet.</p>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'

interface Point {
  label: string
  date?: string
  value: number
}

const props = defineProps<{ points: Point[] }>()
defineEmits<{ (event: 'select', label: string): void }>()

const hovered = ref<number | null>(null)
const left = 48
const right = 348
const top = 24
const bottom = 184

const scaleMax = computed(() => {
  const maximum = Math.max(...props.points.map((point) => point.value), 0)
  if (maximum <= 0) return 1
  const step = maximum <= 10 ? 2 : maximum <= 50 ? 10 : 20
  return Math.ceil(maximum / step) * step
})

const plottedPoints = computed(() =>
  props.points.map((point, index) => ({
    ...point,
    index,
    x: left + (index / Math.max(props.points.length - 1, 1)) * (right - left),
    y: bottom - (point.value / scaleMax.value) * (bottom - top),
    shortLabel: shortDate(point.date ?? point.label),
  })),
)

const linePoints = computed(() => plottedPoints.value.map(({ x, y }) => `${x},${y}`).join(' '))
const areaPoints = computed(() => {
  const first = plottedPoints.value[0]
  const last = plottedPoints.value.at(-1)
  if (!first || !last) return ''
  return `${first.x},${bottom} ${linePoints.value} ${last.x},${bottom}`
})
const yTicks = computed(() => {
  const maximum = scaleMax.value
  return [0, maximum / 2, maximum].map((value) => ({
    value,
    y: bottom - (value / maximum) * (bottom - top),
  }))
})
const dateTicks = computed(() => {
  const lastIndex = plottedPoints.value.length - 1
  const indices = new Set([0, Math.round(lastIndex / 2), lastIndex])
  return plottedPoints.value.filter((point) => indices.has(point.index))
})
const hoveredPoint = computed(() =>
  hovered.value === null ? null : (plottedPoints.value[hovered.value] ?? null),
)

function shortDate(label: string) {
  const date = new Date(label)
  if (Number.isNaN(date.getTime())) return label
  return date.toLocaleDateString(undefined, { month: 'numeric', day: 'numeric' })
}
</script>

<style scoped>
.chart-wrap {
  height: 230px;
}

svg {
  display: block;
  width: 100%;
  height: 100%;
  overflow: visible;
}

.axis-line {
  stroke: var(--stats-axis);
  stroke-width: 0.8;
}

.axis-label,
.axis-title,
.point-value {
  fill: var(--stats-axis);
  font-size: 9px;
}

.axis-title {
  font-size: 10px;
}

.point-value {
  fill: var(--foreground);
  font-weight: 700;
}

.grid-line {
  stroke: var(--stats-grid-line);
  stroke-dasharray: 2 3;
}

.score-area {
  fill: var(--stats-accent-soft);
}

.score-line {
  fill: none;
  stroke: var(--stats-accent);
  stroke-width: 2;
  stroke-linejoin: round;
  stroke-linecap: round;
}

.score-point {
  fill: var(--stats-accent);
  stroke: var(--stats-marker-stroke);
  stroke-width: 1;
  cursor: pointer;
}

.stats-empty {
  margin: 0.5rem 0 0;
  color: var(--stats-muted);
  font-size: var(--text-sm);
}
</style>
