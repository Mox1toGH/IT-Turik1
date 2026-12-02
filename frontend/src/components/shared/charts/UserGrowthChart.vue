<template>
  <div v-if="points.length" class="growth-chart">
    <div class="legend"><span class="legend-dot" /> New registrations</div>
    <svg viewBox="0 0 360 230" role="img" aria-label="Daily new user registrations over the last 30 days">
      <g v-for="tick in yTicks" :key="tick.value">
        <line class="grid-line" :x1="left" :y1="tick.y" :x2="right" :y2="tick.y" />
        <text class="axis-label" :x="left - 8" :y="tick.y + 4" text-anchor="end">
          {{ tick.value }}
        </text>
      </g>
      <line class="axis-line" :x1="left" :y1="top" :x2="left" :y2="bottom" />
      <line class="axis-line" :x1="left" :y1="bottom" :x2="right" :y2="bottom" />
      <polyline class="growth-line" :points="linePoints" />
      <circle
        v-for="point in plottedPoints"
        :key="point.date"
        class="growth-point"
        :cx="point.x"
        :cy="point.y"
        r="2.5"
      >
        <title>{{ point.date }}: {{ point.count }} registrations</title>
      </circle>
      <g v-for="point in dateTicks" :key="point.date">
        <line class="axis-line" :x1="point.x" :y1="bottom" :x2="point.x" :y2="bottom + 4" />
        <text class="axis-label" :x="point.x" :y="bottom + 17" text-anchor="middle">
          {{ point.shortDate }}
        </text>
      </g>
      <text class="axis-title" x="193" y="222" text-anchor="middle">Date</text>
      <text class="axis-title" x="12" y="96" text-anchor="middle" transform="rotate(-90 12 96)">
        Registrations
      </text>
    </svg>
  </div>
  <p v-else class="stats-empty">No registration history available.</p>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Point {
  date: string
  count: number
}

const props = defineProps<{ points: Point[] }>()

const left = 48
const right = 348
const top = 28
const bottom = 184
const maxCount = computed(() => Math.max(...props.points.map((point) => point.count), 1))

const plottedPoints = computed(() =>
  props.points.map((point, index) => ({
    ...point,
    x: left + (index / Math.max(props.points.length - 1, 1)) * (right - left),
    y: bottom - (point.count / maxCount.value) * (bottom - top),
    shortDate: new Date(`${point.date}T00:00:00`).toLocaleDateString(undefined, {
      month: 'numeric',
      day: 'numeric',
    }),
  })),
)

const linePoints = computed(() => plottedPoints.value.map(({ x, y }) => `${x},${y}`).join(' '))
const yTicks = computed(() => {
  const maximum = maxCount.value
  const values = [...new Set([0, Math.ceil(maximum / 2), maximum])]
  return values.map((value) => ({
    value,
    y: bottom - (value / maximum) * (bottom - top),
  }))
})
const dateTicks = computed(() => {
  const lastIndex = plottedPoints.value.length - 1
  return plottedPoints.value.filter((_, index) =>
    [0, Math.round(lastIndex / 4), Math.round(lastIndex / 2), Math.round((lastIndex * 3) / 4), lastIndex].includes(index),
  )
})
</script>

<style scoped>
.growth-chart {
  height: 230px;
}

svg {
  display: block;
  width: 100%;
  height: calc(100% - 18px);
  overflow: visible;
}

.legend {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  color: var(--stats-muted);
  font-size: 0.72rem;
}

.legend-dot {
  width: 0.55rem;
  height: 0.55rem;
  border-radius: 50%;
  background: var(--stats-accent);
}

.grid-line {
  stroke: var(--stats-grid-line);
  stroke-dasharray: 2 3;
}

.axis-line {
  stroke: var(--stats-axis);
  stroke-width: 0.8;
}

.axis-label,
.axis-title {
  fill: var(--stats-axis);
  font-size: 9px;
}

.axis-title {
  font-size: 10px;
}

.growth-line {
  fill: none;
  stroke: var(--stats-accent);
  stroke-width: 2;
  stroke-linejoin: round;
  stroke-linecap: round;
}

.growth-point {
  fill: var(--stats-accent);
  stroke: var(--stats-marker-stroke);
  stroke-width: 1;
}

.stats-empty {
  color: var(--stats-muted);
  font-size: var(--text-sm);
}
</style>
