<template>
  <div class="chart-wrap">
    <div style="display: grid; gap: 10px; padding-top: 6px">
      <div
        v-for="item in items"
        :key="item.label"
        class="progress-row"
      >
        <span class="axis-text">{{ item.label }}</span>
        <div
          class="progress-track"
          @click="$emit('select', item.label)"
        >
          <div
            :style="{
              width: `${Math.min(Math.max(item.percent, 0), 100)}%`,
              height: '100%',
              background: 'var(--stats-accent)',
              transition: 'width .5s ease',
            }"
          />
        </div>
        <span class="axis-text">{{ item.percent.toFixed(0) }}%</span>
        <div v-if="showScale" class="progress-scale" aria-hidden="true">
          <span>0%</span><span>50%</span><span>100%</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
interface Item {
  label: string
  percent: number
}

withDefaults(defineProps<{ items: Item[]; showScale?: boolean }>(), { showScale: false })
defineEmits<{
  (e: 'select', label: string): void
}>()
</script>

<style scoped>
.progress-row {
  display: grid;
  grid-template-columns: 120px minmax(0, 1fr) 44px;
  gap: 8px;
  align-items: center;
}

.progress-track {
  height: 12px;
  overflow: hidden;
  border-radius: 999px;
  background: var(--stats-track);
  cursor: pointer;
}

.progress-scale {
  grid-column: 2;
  display: flex;
  justify-content: space-between;
  margin-top: -6px;
  color: var(--stats-muted);
  font-size: 0.6rem;
}
</style>
