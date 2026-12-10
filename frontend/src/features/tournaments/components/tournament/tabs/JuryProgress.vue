<template>
  <ui-card class="jury-progress-card">
    <template #header>
      <div class="progress-header">
        <div>
          <h2>Jury evaluation progress</h2>
          <p class="section-subtitle">
            See which jurors have submitted scores and which submissions are still being reviewed.
          </p>
        </div>
        <ui-badge variant="gray">{{ totalSubmissions }} submissions</ui-badge>
      </div>
    </template>

    <ui-query-block :query="submissionsQuery">
      <ui-query-field>
        <template #skeleton>
          <div class="progress-list">
            <ui-skeleton v-for="index in 3" :key="index" variant="rect" height="150px" />
          </div>
        </template>

        <ui-empty-card
          v-if="submissions.length === 0"
          title="No submissions yet"
          message="Submissions will appear here with their assigned jurors and evaluation status."
        />

        <div v-else class="progress-list">
          <ui-collapsible
            v-for="round in roundGroups"
            :key="round.id"
            :open="isRoundExpanded(round.id)"
            class="round-section"
            @update:open="setRoundExpanded(round.id, $event)"
          >
            <template #trigger>
              <span class="round-toggle-main">
                <strong>{{ round.name }}</strong>
                <span class="round-summary">{{ roundSummary(round) }}</span>
              </span>
            </template>

            <div class="round-submissions">
              <ui-collapsible
                v-for="submission in round.submissions"
                :key="submission.id"
                :open="isTeamExpanded(submission.id)"
                class="team-collapsible"
                @update:open="setTeamExpanded(submission.id, $event)"
              >
                <template #trigger>
                  <span class="team-trigger">
                    <span>
                      <span class="eyebrow">
                        {{ submission.round_details.name || `Round ${submission.round}` }}
                      </span>
                      <strong class="team-name">{{ submission.team_details.name }}</strong>
                    </span>
                    <ui-badge :variant="submissionBadge(submission)">
                      {{ evaluationSummary(submission) }}
                    </ui-badge>
                  </span>
                </template>

                <p v-if="submission.assignments.length === 0" class="no-jury text-muted">
                  No jurors assigned to this submission.
                </p>

                <div v-else class="jury-list">
                  <section
                    v-for="assignment in orderedAssignments(submission)"
                    :key="assignment.id"
                    class="jury-review"
                    :class="{
                      'jury-review--overdue': isAssignmentOverdue(submission, assignment),
                    }"
                  >
                    <div class="jury-review-heading">
                      <div>
                        <h4>{{ assignment.jury.full_name || assignment.jury.username }}</h4>
                        <p class="text-muted">
                          {{
                            assignment.evaluation
                              ? `Submitted ${formatDate(assignment.evaluation.created_at)}`
                              : `Assigned ${formatDate(assignment.created_at)}`
                          }}
                        </p>
                      </div>
                      <ui-badge :variant="assignment.evaluation ? 'green' : 'gray'">
                        {{ assignment.evaluation ? 'Score submitted' : 'Still reviewing' }}
                      </ui-badge>
                    </div>

                    <div v-if="assignment.evaluation" class="evaluation-details">
                      <div class="score-summary">
                        <div>
                          <span class="text-muted">Total score</span>
                          <strong>
                            {{ assignment.evaluation.total_score }} /
                            {{ roundMaxScore(submission) }}
                          </strong>
                        </div>
                        <div>
                          <span class="text-muted">Final score</span>
                          <strong>{{
                            Number(assignment.evaluation.final_score).toFixed(2)
                          }}</strong>
                        </div>
                      </div>

                      <div class="criterion-list">
                        <div
                          v-for="score in assignment.evaluation.scores"
                          :key="`${assignment.id}-${score.criterion_id}`"
                          class="criterion-row"
                        >
                          <span>{{ score.criterion_name || score.criterion_id }}</span>
                          <strong>
                            {{ score.score }} /
                            {{ criterionMaxScore(submission, score.criterion_id) }}
                          </strong>
                        </div>
                      </div>

                      <p v-if="assignment.evaluation.comment" class="evaluation-comment">
                        {{ assignment.evaluation.comment }}
                      </p>
                    </div>
                  </section>
                </div>
              </ui-collapsible>
            </div>
          </ui-collapsible>
        </div>

        <ui-pagination
          v-if="totalSubmissions > pageSize"
          v-model="currentPage"
          :total-items="totalSubmissions"
          :page-size="pageSize"
        />
      </ui-query-field>
    </ui-query-block>
  </ui-card>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { keepPreviousData } from '@tanstack/vue-query'
import UiBadge, { type Variants } from '@/components/ui/UiBadge'
import UiCard from '@/components/ui/UiCard'
import UiCollapsible from '@/components/ui/UiCollapsible'
import UiEmptyCard from '@/components/ui/UiEmptyCard'
import UiPagination from '@/components/ui/UiPagination'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import { useListTournamentSubmissions } from '@/api/tournaments/tournaments'
import { formatDate } from '@/lib/date'
import type { SubmissionResponse } from '@/api/backendAPINinja.schemas'

interface Props {
  tournamentId: number
}

const props = defineProps<Props>()
const currentPage = ref(1)
const pageSize = 20
const params = computed(() => ({ page: currentPage.value, page_size: pageSize }))
const submissionsQuery = useListTournamentSubmissions(props.tournamentId, params, {
  query: { placeholderData: keepPreviousData },
})
const submissions = computed(() => submissionsQuery.data.value?.items ?? [])
const totalSubmissions = computed(() => submissionsQuery.data.value?.count ?? 0)
const expandedRoundIds = ref<Set<number>>(new Set())
const expandedTeamIds = ref<Set<number>>(new Set())

const roundGroups = computed(() => {
  const groups = new Map<number, { id: number; name: string; submissions: SubmissionResponse[] }>()

  for (const submission of submissions.value) {
    const roundId = submission.round_details.id
    const group = groups.get(roundId) ?? {
      id: roundId,
      name: submission.round_details.name || `Round ${roundId}`,
      submissions: [],
    }
    group.submissions.push(submission)
    groups.set(roundId, group)
  }

  return [...groups.values()].sort((first, second) => {
    const firstDate = submissions.value.find((item) => item.round === first.id)?.round_details
      .start_date
    const secondDate = submissions.value.find((item) => item.round === second.id)?.round_details
      .start_date
    return (firstDate ?? '').localeCompare(secondDate ?? '')
  })
})

function isRoundExpanded(roundId: number) {
  return expandedRoundIds.value.has(roundId)
}

function setRoundExpanded(roundId: number, expanded: boolean) {
  const ids = new Set(expandedRoundIds.value)
  if (expanded) ids.add(roundId)
  else ids.delete(roundId)
  expandedRoundIds.value = ids
}

function isTeamExpanded(teamId: number) {
  return expandedTeamIds.value.has(teamId)
}

function isAssignmentOverdue(
  submission: SubmissionResponse,
  assignment: SubmissionResponse['assignments'][number],
) {
  if (assignment.evaluation) return false

  const endDate = new Date(submission.round_details.end_date)
  return !Number.isNaN(endDate.getTime()) && Date.now() > endDate.getTime()
}

function setTeamExpanded(teamId: number, expanded: boolean) {
  const ids = new Set(expandedTeamIds.value)
  if (expanded) ids.add(teamId)
  else ids.delete(teamId)
  expandedTeamIds.value = ids
}

function roundSummary(round: (typeof roundGroups.value)[number]) {
  const assignments = round.submissions.flatMap((submission) => submission.assignments)
  const evaluated = assignments.filter((assignment) => assignment.evaluation).length
  return `${round.submissions.length} submissions · ${evaluated}/${assignments.length} evaluations submitted`
}

function orderedAssignments(submission: SubmissionResponse) {
  return [...submission.assignments].sort((first, second) => {
    const firstName = (first.jury.full_name || first.jury.username).toLowerCase()
    const secondName = (second.jury.full_name || second.jury.username).toLowerCase()
    return firstName.localeCompare(secondName)
  })
}

function evaluationSummary(submission: SubmissionResponse) {
  const completed = submission.assignments.filter((assignment) => assignment.evaluation).length
  return `${completed}/${submission.assignments.length} jurors evaluated`
}

function submissionBadge(submission: SubmissionResponse): Variants {
  if (submission.assignments.length === 0) return 'gray'
  return submission.assignments.every((assignment) => assignment.evaluation) ? 'green' : 'primary'
}

function roundMaxScore(submission: SubmissionResponse) {
  return submission.round_details.criteria.reduce(
    (sum, criterion) => sum + Number(criterion.max_score || 0),
    0,
  )
}

function criterionMaxScore(submission: SubmissionResponse, criterionId: string) {
  const criterion = submission.round_details.criteria.find((item) => item.id === criterionId)
  return Number(criterion?.max_score || 0)
}
</script>

<style scoped>
.jury-progress-card {
  min-width: 0;
}

.progress-header,
.jury-review-heading {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

.progress-header h2,
.jury-review-heading h4 {
  margin: 0;
}

.progress-header .section-subtitle {
  margin: 0.3rem 0 0;
}

.progress-list {
  display: grid;
  gap: 1rem;
}

.round-section {
  min-width: 0;
  overflow: hidden;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--subtle);
}

.round-toggle-main {
  display: grid;
  gap: 0.25rem;
}

.round-summary {
  color: var(--muted-foreground);
  font-size: var(--text-sm);
  font-weight: 400;
}

.round-submissions {
  display: grid;
  gap: 0.75rem;
}

.team-collapsible {
  background: var(--background);
}

.eyebrow {
  margin: 0 0 0.25rem;
  color: var(--muted-foreground);
  font-size: var(--text-sm);
}

.team-trigger {
  display: flex;
  min-width: 0;
  flex: 1;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

.team-name {
  display: block;
}

.jury-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 430px), 430px));
  align-items: start;
  gap: 0.75rem;
}

.jury-review {
  display: grid;
  gap: 0.75rem;
  width: 100%;
  max-width: 430px;
  box-sizing: border-box;
  padding: 0.85rem;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--card);
}

.jury-review--overdue {
  border-color: color-mix(in srgb, var(--destructive) 32%, var(--border));
  background: color-mix(in srgb, var(--destructive) 7%, var(--card));
}

.jury-review-heading h4 {
  font-size: 0.95rem;
}

.jury-review-heading p {
  margin: 0.2rem 0 0;
  font-size: var(--text-sm);
}

.evaluation-details {
  display: grid;
  gap: 0.75rem;
}

.score-summary {
  display: flex;
  flex-wrap: wrap;
  gap: 1.5rem;
}

.score-summary > div {
  display: grid;
  gap: 0.2rem;
}

.criterion-list {
  display: grid;
}

.criterion-row {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.45rem 0;
  border-top: 1px solid var(--border);
}

.evaluation-comment {
  margin: 0;
  padding-left: 0.65rem;
  border-left: 3px solid var(--primary);
  color: var(--muted-foreground);
  white-space: pre-wrap;
}

.no-jury {
  margin: 0;
}

@media (max-width: 640px) {
  .progress-header,
  .jury-review-heading {
    flex-direction: column;
    align-items: stretch;
  }

  .team-trigger {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
