<template>
  <div class="chart-wrap">
    <div
      v-for="member in sorted"
      :key="member.label"
      class="member-row"
    >
      <span class="axis-text member-name" :title="member.label">{{ member.label }}</span>
      <div
        class="member-track"
        @mouseenter="hover = member.label"
        @mouseleave="hover = null"
        @click="$emit('select', member.label)"
      >
        <div
          :style="{
            width: `${(member.value / max) * 100}%`,
            background: hover === member.label ? 'color-mix(in srgb, var(--stats-accent) 82%, transparent)' : 'var(--stats-accent)',
            height: '100%',
            transition: 'all .2s ease',
          }"
        />
      </div>
      <span class="axis-text">{{ formatValue(member.value) }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'

interface Item {
  label: string
  value: number
}
interface Props {
  items: Item[]
  valueFormat?: 'integer' | 'decimal'
}
defineEmits<{
  (e: 'select', label: string): void
}>()
const props = defineProps<Props>()
const valueFormat = props.valueFormat ?? 'decimal'
const hover = ref<string | null>(null)
const sorted = computed(() => [...props.items].sort((a, b) => b.value - a.value))
const max = computed(() => Math.max(...sorted.value.map((item) => item.value), 1))

function formatValue(value: number) {
  return valueFormat === 'integer' ? Math.round(value).toLocaleString() : value.toFixed(1)
}
</script>

<style scoped>
.member-name {
  min-width: 0;
  overflow-wrap: anywhere;
}

.member-track {
  height: 10px;
  overflow: hidden;
  border: 1px solid var(--border);
  border-radius: 999px;
  background: var(--stats-track);
  cursor: pointer;
}

.member-row {
  display: grid;
  grid-template-columns: minmax(90px, 1fr) minmax(50px, 2fr) max-content;
  gap: 8px;
  align-items: center;
  margin-bottom: 8px;
}
</style>
