<template>
  <ui-card class="jury-evaluations-card">
    <template #header>
      <div>
        <h2>My evaluations</h2>
        <p class="text-muted">Progress on your assigned submissions.</p>
      </div>
    </template>

    <ui-query-block :query="assignmentsQuery" title="evaluations">
      <template #error>
        <p class="text-muted">Unable to load evaluation progress.</p>
      </template>
      <ui-query-field>
        <template #skeleton>
          <ui-skeleton variant="rect" width="65%" height="24px" />
        </template>
        <p class="progress">{{ evaluatedCount }} of {{ totalCount }} evaluated</p>
        <router-link class="quick-link" to="/evaluation">Open evaluations</router-link>
      </ui-query-field>
    </ui-query-block>
  </ui-card>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useListJuryAssignments } from '@/api/evaluation/evaluation'
import UiCard from '@/components/ui/UiCard'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { UiQueryBlock, UiQueryField } from '@/components/query'

const assignmentsQuery = useListJuryAssignments({ page: 1, page_size: 100 })
const totalCount = computed(() => assignmentsQuery.data.value?.count ?? 0)
const evaluatedCount = computed(() => assignmentsQuery.data.value?.evaluated_count ?? 0)
</script>

<style scoped>
.progress {
  margin: 0 0 0.65rem;
  color: var(--foreground);
  font-size: var(--text-lg);
  font-weight: 800;
}

.quick-link {
  color: var(--muted-foreground);
  font-weight: 800;
  text-decoration: none;
}

.quick-link:hover {
  text-decoration: underline;
}
</style>
