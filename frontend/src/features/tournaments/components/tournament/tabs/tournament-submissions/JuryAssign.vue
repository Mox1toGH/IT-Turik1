<template>
  <ui-card class="jury-assign-shell">
    <template #header>
      <div class="submissions-header">
        <ui-query-field :loading="isLoading">
          <template #skeleton>
            <ui-skeleton variant="rect" width="150px" />
          </template>

          <h2 v-if="closedRound">Round: "{{ closedRound.name }}"</h2>
          <h2 v-else class="text-muted no-closed-round">No round with closed submissions</h2>
        </ui-query-field>
        <span v-if="hasUnsavedAssignments || saveError" class="unsaved-status" role="alert">
          {{ saveError || assignmentIssueMessage || 'Unsaved assignment changes' }}
        </span>
        <div class="header-actions">
          <ui-select
            multiple
            v-model="assignJuryForAll"
            :options="juryOptions"
            placeholder="Assign jury to all"
            class="jury-select jury-select-all"
            :is-error="isFailedToFetchJury"
            :error="juryFetchError?.message"
            :is-loading="isFetchingJury"
            :disabled="
              isLoading || isPending || noClosedRound || props.tournamentStatus === 'finished'
            "
          />
          <ui-button
            variant="secondary"
            @click="applyJuryToAllSubmissions"
            :disabled="
              isLoading || isPending || noClosedRound || props.tournamentStatus === 'finished'
            "
          >
            Apply to all
          </ui-button>
          <ui-button
            @click="handleAssignJury"
            class="assign-btn"
            :disabled="
              isLoading ||
              isPending ||
              !hasUnsavedAssignments ||
              !!assignmentIssueMessage ||
              noClosedRound ||
              props.tournamentStatus === 'finished'
            "
          >
            <LoaderCircle class="animate-spin" v-if="isPending" />Save assignments
          </ui-button>
        </div>
      </div>
    </template>

    <ui-query-block :query="cardQuery" title="submissions">
      <div v-if="submissions.length" class="table-head">
        <span>Team</span>
        <span>Submitted On</span>
        <span>Assigned Jury</span>
        <span style="text-align: end">Actions</span>
      </div>

      <ui-query-field>
        <template #skeleton>
          <jury-assign-skeleton />
        </template>

        <div v-if="submissions.length" class="submissions-table">
          <jury-assign-row
            v-for="submission in submissions"
            :key="submission.id"
            :submission="submission"
            v-model:assigned="assignedJury[submission.id]"
            :jury-options="juryOptions"
            :is-failed-to-fetch-jury="isFailedToFetchJury"
            :jury-fetch-error-message="juryFetchError?.message"
            :is-fetching-jury="isFetchingJury"
            :is-saving="isPending"
            :has-unsaved-assignment="isAssignmentPending(submission.id)"
            :team-abbr="teamAbbr"
            :jury-label="juryLabel"
          />
        </div>
        <ui-empty-card
          v-else
          title="No submissions to evaluate yet"
          message="Assignments appear once teams submit to the closed round."
        />
      </ui-query-field>
    </ui-query-block>
  </ui-card>
</template>

<script setup lang="ts">
import UiButton from '@/components/ui/UiButton'
import UiCard from '@/components/ui/UiCard'
import UiEmptyCard from '@/components/ui/UiEmptyCard'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import { onBeforeUnmount, onMounted } from 'vue'
import { onBeforeRouteLeave, onBeforeRouteUpdate } from 'vue-router'
import UiSelect from '@/components/ui/UiSelect'
import JuryAssignSkeleton from './JuryAssignSkeleton.vue'
import { LoaderCircle } from 'lucide-vue-next'
import JuryAssignRow from './JuryAssignRow.vue'
import { useJuryAssign } from '../../../../composables/useJuryAssign'
import type { TournamentStatus } from '@/api/backendAPINinja.schemas'

interface Props {
  tournamentId: number
  tournamentStatus: TournamentStatus
}

const props = defineProps<Props>()

const {
  closedRound,
  submissions,
  noClosedRound,
  isLoading,
  cardQuery,
  juryOptions,
  juryFetchError,
  isFetchingJury,
  isFailedToFetchJury,
  assignJuryForAll,
  assignedJury,
  isAssignmentPending,
  hasUnsavedAssignments,
  assignmentIssueMessage,
  saveError,
  isPending,
  applyJuryToAllSubmissions,
  handleAssignJury,
  juryLabel,
  teamAbbr,
} = useJuryAssign(() => props.tournamentId)

const confirmDiscard = () =>
  window.confirm('You have unsaved jury assignments. Leave without saving?')

onBeforeRouteLeave(() => !hasUnsavedAssignments.value || confirmDiscard())
onBeforeRouteUpdate((to, from) => {
  if (!hasUnsavedAssignments.value) return true
  const leavingSubmissionsTab = to.path !== from.path || to.query.section !== 'submissions'
  return !leavingSubmissionsTab || confirmDiscard()
})

function warnBeforeUnload(event: BeforeUnloadEvent) {
  if (!hasUnsavedAssignments.value) return
  event.preventDefault()
  event.returnValue = ''
}

onMounted(() => window.addEventListener('beforeunload', warnBeforeUnload))
onBeforeUnmount(() => window.removeEventListener('beforeunload', warnBeforeUnload))
</script>

<style scoped>
.submissions-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  padding-bottom: 1rem;
  margin-bottom: 1rem;
  border-bottom: 1px solid var(--border);
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.unsaved-status {
  align-self: center;
  color: var(--warning);
  font-size: var(--text-sm);
  font-weight: 600;
}

.jury-assign-shell {
  min-width: 0;
}

.no-closed-round {
  font-size: var(--text-lg);
}

.submissions-table {
  display: grid;
}

.table-head,
.table-row {
  display: grid;
  grid-template-columns: 2.5fr 2fr 2.3fr 2fr;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
}

.table-head {
  color: var(--muted-foreground);
  font-weight: 700;
  border-bottom: 1px solid var(--border);
}

.table-row {
  border-top: 1px solid var(--border);
}

.table-row:first-child {
  border-top: 0;
}

.team-cell {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.team-avatar {
  width: 2.5rem;
  height: 2.5rem;
  border-radius: 999px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  color: var(--primary-foreground);
  background: var(--primary);
}

.skeleton-lines {
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex: 1;
}

.jury-select-all {
  min-width: 260px;
}

@media (max-width: 820px) {
  .table-head {
    display: none;
  }

  .table-row {
    grid-template-columns: 1fr;
    row-gap: 0.75rem;
  }
}
</style>
