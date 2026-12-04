<template>
  <section class="jury-page page-shell">
    <header class="jury-hero">
      <div class="jury-hero-copy">
        <div class="breadcrumb-label">
          <span>Workspace</span>
          <span aria-hidden="true">/</span>
          <span>Jury</span>
        </div>

        <h1 class="text-6xl">My Evaluations</h1>
        <p class="section-subtitle text-xl">Review and evaluate submitted projects.</p>
      </div>
    </header>

    <div class="jury-rule" aria-hidden="true"></div>

    <ui-query-block :query="assignmentsQuery" title="assignments">
      <section class="evaluation-section">
        <header class="page-controls-header">
          <div class="page-controls">
            <div class="filters-wrap">
              <ui-select
                v-model="selectedRounds"
                :options="roundOptions"
                multiple
                min-width="220px"
                placeholder="Filter by round"
                align-to="left"
                :is-loading="isLoading"
                :is-error="isError"
                error="Failed to fetch rounds"
              />
              <ui-select
                v-model="selectedTournamentIds"
                :options="tournamentOptions"
                multiple
                min-width="220px"
                placeholder="Filter by tournament"
                align-to="left"
                :is-loading="isLoading"
                :is-error="isError"
              />
              <ui-select
                v-model="evaluationStatus"
                :options="evaluationStatusOptions"
                min-width="220px"
                placeholder="Filter by evaluation"
                align-to="left"
                :is-loading="isLoading"
                :is-error="isError"
                error="Failed to fetch assignments"
              />
            </div>

            <ui-query-field class="progress-wrap">
              <template #skeleton>
                <ui-skeleton variant="rect" width="180px" height="16px" />
                <ui-skeleton variant="rect" width="100%" height="8px" />
              </template>
              <p class="progress-text">{{ evaluatedCount }} / {{ totalCount }} evaluated</p>
              <div class="progress-bar">
                <div class="progress-value" :style="{ width: `${progressPercent}%` }" />
              </div>
            </ui-query-field>
          </div>
        </header>

        <ui-query-field>
          <template #skeleton>
            <div class="assignments-grid">
              <ui-card v-for="i in 4" :key="i">
                <ui-skeleton variant="rect" width="60%" height="20px" />
                <ui-skeleton variant="rect" width="30%" height="16px" />
                <ui-skeleton variant="rect" width="100%" height="14px" />
                <ui-skeleton variant="rect" width="80%" height="14px" />
              </ui-card>
            </div>
          </template>
          <assignment-grid :assignments="pagedAssignments" @evaluated="refetch" />
        </ui-query-field>

        <ui-pagination
          v-if="totalCount > pageSize"
          v-model="currentPage"
          :total-items="totalCount"
          :page-size="pageSize"
        />
      </section>
    </ui-query-block>
  </section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useListJuryAssignments } from '@/api/evaluation/evaluation'
import UiPagination from '@/components/ui/UiPagination'
import UiSelect from '@/components/ui/UiSelect'
import UiCard from '@/components/ui/UiCard'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import UiSkeleton from '@/components/ui/UiSkeleton'
import AssignmentGrid from '../components/AssignmentGrid.vue'
import {
  EVALUATION_STATUS_OPTIONS,
  useEvaluationFilters,
} from '../composables/useEvaluationFilters'
import type { ListJuryAssignmentsParams } from '@/api/backendAPINinja.schemas'

const route = useRoute()
const assignmentQueryParams = ref<ListJuryAssignmentsParams>({})
watch(
  () => route.query.submission_id,
  (rawSubmissionId) => {
    const submissionId = Number(
      Array.isArray(rawSubmissionId) ? rawSubmissionId[0] : rawSubmissionId,
    )
    assignmentQueryParams.value =
      Number.isInteger(submissionId) && submissionId > 0
        ? { submission_id: submissionId, page: 1, page_size: 1 }
        : {}
  },
  { immediate: true },
)
const assignmentsQuery = useListJuryAssignments(assignmentQueryParams)
const { data: assignmentsResponse, isLoading, isError, refetch } = assignmentsQuery

const assignments = computed(() => assignmentsResponse.value?.items ?? [])

const evaluationStatusOptions = EVALUATION_STATUS_OPTIONS

const {
  selectedRounds,
  selectedTournamentIds,
  evaluationStatus,
  currentPage,
  pageSize,
  roundOptions,
  tournamentOptions,
  pagedAssignments,
  totalCount,
  evaluatedCount,
  progressPercent,
} = useEvaluationFilters(assignments)
</script>

<style scoped>
.jury-page {
  gap: 1.4rem;
}

.jury-hero {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 1.5rem;
}

.jury-hero-copy {
  min-width: 0;
}

.breadcrumb-label {
  display: inline-flex;
  align-items: center;
  gap: 0.7rem;
  margin-bottom: 0.75rem;
  color: var(--muted-foreground);
  font-size: var(--text-sm);
  line-height: var(--text-sm--line-height);
  font-weight: 800;
  letter-spacing: 0.16em;
  text-transform: uppercase;
}

.jury-hero h1 {
  margin: 0;
  max-width: 760px;
  color: var(--foreground);
  font-size: var(--text-4xl);
  line-height: var(--text-4xl--line-height);
  font-family: var(--font-display);
  font-weight: 800;
}

.jury-hero .section-subtitle {
  margin: 0.45rem 0 0;
  max-width: 780px;
  font-size: var(--text-base);
  line-height: var(--text-base--line-height);
}

.hero-actions {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
  justify-content: flex-end;
  align-items: center;
}

.jury-rule {
  height: 1px;
  margin: 0.7rem 0 0.9rem;
  background: var(--border);
}

.evaluation-section {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.page-controls {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

.filters-wrap {
  display: flex;
  flex-wrap: wrap;
  gap: 0.65rem;
}

.progress-wrap {
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
  width: 280px;
  max-width: 100%;
}

.progress-text {
  margin: 0;
  text-align: right;
  color: var(--muted-foreground);
}

.progress-bar {
  height: 8px;
  border-radius: 999px;
  overflow: hidden;
  border: 1px solid var(--border);
  background: var(--track);
}

.progress-value {
  height: 100%;
  background: var(--primary);
  transition: width 0.2s ease;
}

@media (max-width: 760px) {
  .jury-page {
    padding: 1rem 1rem 2rem;
  }

  .jury-hero {
    align-items: stretch;
    flex-direction: column;
    gap: 1rem;
  }

  .jury-hero h1 {
    font-size: var(--text-3xl);
    line-height: var(--text-3xl--line-height);
  }

  .jury-hero .section-subtitle {
    font-size: var(--text-sm);
    line-height: var(--text-sm--line-height);
  }

  .hero-actions {
    justify-content: flex-start;
  }
}

@media (max-width: 768px) {
  .page-controls {
    flex-direction: column;
  }

  .filters-wrap {
    width: 100%;
  }

  .progress-wrap {
    width: 100%;
  }

  .progress-text {
    text-align: left;
  }
}
</style>
