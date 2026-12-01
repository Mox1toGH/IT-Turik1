<template>
  <div v-if="cells.length" class="heatmap-chart">
    <p class="chart-note">{{ caption }}</p>
    <div class="heatmap-grid">
      <button
        v-for="cell in cells"
        :key="cell.label"
        class="heat-cell"
        :aria-label="`${formatLabel(cell.label)}: ${cell.value} ${unit}`"
        :title="`${formatLabel(cell.label)}: ${cell.value} ${unit}`"
        :style="{ opacity: 0.15 + (cell.value / opacityScale) * 0.85 }"
        @click="$emit('select', cell.label)"
      >
        <span>{{ cell.value }}</span>
        <small>{{ formatLabel(cell.label) }}</small>
      </button>
    </div>
    <div class="heatmap-scale" aria-label="Value scale">
      <span>Fewer</span><span class="scale-gradient" /><span>More</span>
      <span class="scale-counts">Scale: {{ minValue }} to {{ maxValue }} {{ unit }}</span>
    </div>
  </div>
  <p v-else class="stats-empty">No data available.</p>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Cell {
  label: string
  value: number
}

const props = withDefaults(
  defineProps<{ cells: Cell[]; caption?: string; unit?: string }>(),
  { caption: 'Daily values', unit: 'events' },
)
defineEmits<{
  (e: 'select', label: string): void
}>()

const maxValue = computed(() => Math.max(...props.cells.map((cell) => cell.value), 0))
const opacityScale = computed(() => Math.max(maxValue.value, 1))
const minValue = computed(() => Math.min(...props.cells.map((cell) => cell.value), 0))

function formatLabel(value: string) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) return value
  return new Date(`${value}T00:00:00`).toLocaleDateString(undefined, {
    month: 'numeric',
    day: 'numeric',
  })
}
</script>

<style scoped>
.heatmap-chart {
  display: grid;
  gap: 0.5rem;
}

.chart-note,
.stats-empty {
  margin: 0;
  color: var(--stats-muted);
  font-size: var(--text-sm);
}

.heatmap-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 5px;
}

.heat-cell {
  display: grid;
  min-width: 0;
  min-height: 39px;
  align-content: center;
  justify-items: center;
  gap: 1px;
  border: 1px solid var(--border);
  border-radius: 7px;
  background: var(--stats-accent);
  color: var(--primary-foreground);
  cursor: pointer;
}

.heat-cell span {
  font-size: 0.75rem;
  font-weight: 600;
}

.heat-cell small {
  font-size: 0.55rem;
}

.heat-cell:hover {
  outline: 2px solid var(--stats-accent);
  outline-offset: 1px;
}

.heatmap-scale {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  color: var(--stats-muted);
  font-size: 0.65rem;
}

.scale-gradient {
  width: 48px;
  height: 8px;
  border-radius: 999px;
  background: linear-gradient(90deg, color-mix(in srgb, var(--stats-accent) 15%, transparent), var(--stats-accent));
}

.scale-counts {
  margin-left: auto;
}
</style>
