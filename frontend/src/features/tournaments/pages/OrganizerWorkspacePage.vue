<template>
  <section class="page-shell">
    <header class="page-hero">
      <div>
        <p class="section-eyebrow">Workspace / Organizer</p>
        <h1 class="text-4xl">Organizer workspace</h1>
        <p class="section-subtitle">
          Track tournament progress and open the tools for participants, rounds, submissions, and
          schedules.
        </p>
      </div>
      <div class="hero-actions">
        <ui-button as-link to="/tournaments/create">Create tournament</ui-button>
        <ui-popover
          header="Tournament lists"
          min-width="190px"
          :max-width="'min(240px, calc(100vw - 32px))'"
          side="bottom"
          align="end"
        >
          <template #trigger="{ isOpen }">
            <ui-button variant="secondary" :aria-expanded="isOpen">Browse</ui-button>
          </template>
          <template #default="{ close }">
            <nav class="action-menu" aria-label="Tournament lists">
              <router-link class="menu-link" to="/tournaments" @click="close">
                Browse tournaments
              </router-link>
              <router-link class="menu-link" to="/tournaments/archive" @click="close">
                Archive
              </router-link>
            </nav>
          </template>
        </ui-popover>
      </div>
    </header>

    <ui-query-block :query="overviewQuery" title="organizer workspace">
      <ui-query-field>
        <template #skeleton>
          <div class="summary-grid">
            <ui-skeleton v-for="item in 4" :key="item" variant="rect" height="94px" />
          </div>
          <div class="tournament-list">
            <ui-skeleton v-for="item in 3" :key="item" variant="rect" height="220px" />
          </div>
        </template>

        <div class="summary-grid">
          <ui-card class="summary-card">
            <span class="text-sm text-muted">Managed tournaments</span>
            <strong class="text-2xl">{{ overview?.summary.managed_tournaments ?? 0 }}</strong>
          </ui-card>
          <ui-card class="summary-card">
            <span class="text-sm text-muted">Running</span>
            <strong class="text-2xl">{{ overview?.summary.running ?? 0 }}</strong>
          </ui-card>
          <ui-card class="summary-card">
            <span class="text-sm text-muted">In registration</span>
            <strong class="text-2xl">{{ overview?.summary.registration ?? 0 }}</strong>
          </ui-card>
          <ui-card class="summary-card">
            <span class="text-sm text-muted">Drafts</span>
            <strong class="text-2xl">{{ overview?.summary.draft ?? 0 }}</strong>
          </ui-card>
          <ui-card class="summary-card">
            <span class="text-sm text-muted">Finished</span>
            <strong class="text-2xl">{{ overview?.summary.finished ?? 0 }}</strong>
          </ui-card>
          <ui-card class="summary-card">
            <span class="text-sm text-muted">Rounds waiting for evaluation</span>
            <strong class="text-2xl attention-value">
              {{ overview?.summary.rounds_waiting_for_evaluation ?? 0 }}
            </strong>
          </ui-card>
        </div>

        <form class="search-form" role="search" @submit.prevent="applySearch">
          <label class="search-field text-sm text-muted">
            <span>Search tournaments</span>
            <ui-input v-model="searchInput" placeholder="Enter a tournament name" />
          </label>
          <label class="search-field search-field--status text-sm text-muted">
            <span>Filter by status</span>
            <ui-select
              v-model="statusFilter"
              :options="statusOptions"
              placeholder="All statuses"
              min-width="160px"
            />
          </label>
          <ui-button type="submit">Search</ui-button>
          <ui-button v-if="hasFilters" type="button" variant="secondary" @click="clearFilters">
            Clear
          </ui-button>
        </form>

        <ui-empty-card
          v-if="!tournaments.length"
          :title="hasFilters ? 'No matching tournaments' : 'No tournaments yet'"
          :message="
            hasFilters
              ? 'Adjust or clear your filters.'
              : 'Create a tournament to manage registration, rounds, and submissions.'
          "
        >
          <template v-if="!hasFilters" #actions>
            <ui-button as-link to="/tournaments/create">Create tournament</ui-button>
          </template>
        </ui-empty-card>

        <div v-else class="tournament-list">
          <ui-card v-for="tournament in tournaments" :key="tournament.id" class="tournament-card">
            <header class="tournament-heading">
              <router-link
                class="tournament-name"
                :to="tournamentPath(tournament.id, undefined, 'tournament-overview')"
              >
                {{ tournament.name }}
              </router-link>
            </header>

            <div class="tournament-meta">
              <div class="tournament-status">
                <span class="card-label">Status</span>
                <ui-badge :variant="statusVariant(tournament.status)">
                  {{ statusLabel(tournament.status) }}
                </ui-badge>
              </div>
              <div>
                <span class="card-label">Registered teams</span>
                <strong>
                  {{ tournament.registered_teams }}
                  {{ tournament.registered_teams === 1 ? 'team' : 'teams' }}
                </strong>
              </div>
              <div>
                <span class="card-label">Next submission deadline</span>
                <router-link
                  v-if="tournament.next_deadline"
                  class="card-link"
                  :to="
                    tournamentPath(
                      tournament.id,
                      'rounds',
                      `tournament-${tournament.id}-next-deadline-end-date`,
                      tournament.next_deadline_round,
                    )
                  "
                >
                  {{ formatDeadline(tournament.next_deadline) }}
                </router-link>
                <strong v-else class="text-muted">No open submission deadline</strong>
              </div>
              <div>
                <span class="card-label">Rounds to evaluate</span>
                <strong v-if="tournament.rounds_waiting_for_action === 0">
                  {{ tournament.rounds_waiting_for_action }}
                </strong>
                <ui-badge v-else variant="orange">
                  {{ tournament.rounds_waiting_for_action }}
                </ui-badge>
              </div>
              <div>
                <span class="card-label">Active round</span>
                <router-link
                  v-if="tournament.active_round_name"
                  class="card-link"
                  :to="
                    tournamentPath(
                      tournament.id,
                      'rounds',
                      `tournament-${tournament.id}-active-round-card`,
                    )
                  "
                >
                  {{ tournament.active_round_name }}
                </router-link>
                <strong v-else>No active round</strong>
              </div>
              <div>
                <span class="card-label">Next round</span>
                <strong>{{ tournament.next_round_name || 'No upcoming round' }}</strong>
              </div>
            </div>

            <div class="tournament-actions">
              <ui-button
                as-link
                size="sm"
                :to="tournamentPath(tournament.id, undefined, 'tournament-overview')"
              >
                Open workspace
              </ui-button>
              <ui-popover
                header="Tournament actions"
                min-width="220px"
                :max-width="'min(280px, calc(100vw - 32px))'"
                side="bottom"
                align="end"
              >
                <template #trigger="{ isOpen }">
                  <ui-button variant="secondary" size="sm" :aria-expanded="isOpen">
                    More actions
                  </ui-button>
                </template>
                <template #default="{ close }">
                  <nav class="action-menu" :aria-label="`${tournament.name} actions`">
                    <router-link
                      class="menu-link"
                      :to="tournamentPath(tournament.id, 'information', 'tournament-participants')"
                      @click="close"
                    >
                      Participants
                    </router-link>
                    <router-link
                      class="menu-link"
                      :to="tournamentPath(tournament.id, 'rounds')"
                      @click="close"
                    >
                      Rounds
                    </router-link>
                    <router-link
                      class="menu-link"
                      :to="tournamentPath(tournament.id, 'submissions', 'tournament-submissions')"
                      @click="close"
                    >
                      Submissions &amp; jury
                    </router-link>
                    <router-link
                      class="menu-link"
                      :to="tournamentPath(tournament.id, 'schedule', 'tournament-schedule')"
                      @click="close"
                    >
                      Schedule &amp; events
                    </router-link>
                    <router-link
                      class="menu-link"
                      :to="tournamentPath(tournament.id, 'management', 'tournament-management')"
                      @click="close"
                    >
                      Settings &amp; banner
                    </router-link>
                    <router-link
                      class="menu-link"
                      :to="`/tournaments/${tournament.id}/edit?hilhilghElem=tournament-edit-details`"
                      @click="close"
                    >
                      Edit details
                    </router-link>
                  </nav>
                </template>
              </ui-popover>
            </div>
          </ui-card>
        </div>
        <ui-pagination
          v-if="(overview?.total ?? 0) > pageSize"
          v-model="page"
          :total-items="overview?.total ?? 0"
          :page-size="pageSize"
        />
      </ui-query-field>
    </ui-query-block>
  </section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { keepPreviousData } from '@tanstack/vue-query'
import UiButton from '@/components/ui/UiButton'
import UiBadge from '@/components/ui/UiBadge'
import UiCard from '@/components/ui/UiCard'
import UiEmptyCard from '@/components/ui/UiEmptyCard'
import UiInput from '@/components/ui/UiInput'
import UiPagination from '@/components/ui/UiPagination'
import UiPopover from '@/components/ui/UiPopover'
import UiSelect, { type SelectOption, type SelectOptionValue } from '@/components/ui/UiSelect'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { useGetOrganizerTournamentOverview } from '@/api/tournaments/tournaments'
import { mapOrganizerTournamentOverview } from '../api/organizerOverview.mapper'
import type { TournamentStatus } from '../types'

const page = ref(1)
const pageSize = 12
const searchInput = ref('')
const search = ref('')
const statusFilter = ref<SelectOptionValue | null>(null)
const statusOptions: SelectOption[] = [
  { value: 'draft', label: 'Draft' },
  { value: 'registration', label: 'Registration' },
  { value: 'running', label: 'Running' },
  { value: 'finished', label: 'Finished' },
]
const hasFilters = computed(() => Boolean(search.value || statusFilter.value))
const overviewParams = computed(() => ({
  page: page.value,
  page_size: pageSize,
  search: search.value || undefined,
  status: isTournamentStatus(statusFilter.value) ? statusFilter.value : undefined,
}))
const overviewQuery = useGetOrganizerTournamentOverview(overviewParams, {
  query: { placeholderData: keepPreviousData },
})
const overview = computed(() =>
  overviewQuery.data.value
    ? mapOrganizerTournamentOverview(overviewQuery.data.value)
    : undefined,
)
const tournaments = computed(() => overview.value?.tournaments ?? [])

function isTournamentStatus(value: SelectOptionValue | null): value is TournamentStatus {
  return value === 'draft' || value === 'registration' || value === 'running' || value === 'finished'
}

function applySearch() {
  search.value = searchInput.value.trim()
  page.value = 1
}

function clearFilters() {
  search.value = ''
  searchInput.value = ''
  statusFilter.value = null
  page.value = 1
}

watch(statusFilter, () => {
  page.value = 1
})

watch(
  () => overview.value?.total,
  (total) => {
    const lastPage = Math.max(1, Math.ceil((total ?? 0) / pageSize))
    if (page.value > lastPage) page.value = lastPage
  },
)

function tournamentPath(
  id: number,
  section?: string,
  highlightId?: string,
  deadlineRound?: string | null,
) {
  const query = [
    section && `section=${encodeURIComponent(section)}`,
    highlightId && `hilhilghElem=${encodeURIComponent(highlightId)}`,
    deadlineRound && `deadlineRound=${encodeURIComponent(deadlineRound)}`,
  ]
    .filter(Boolean)
    .join('&')

  return `/tournaments/${id}${query ? `?${query}` : ''}`
}

function statusLabel(status: string) {
  return status.charAt(0).toUpperCase() + status.slice(1)
}

function statusVariant(status: string): 'green' | 'primary' | 'gray' | 'orange' {
  if (status === 'running') return 'green'
  if (status === 'registration') return 'primary'
  if (status === 'draft') return 'orange'
  return 'gray'
}

function formatDeadline(value: string) {
  return new Intl.DateTimeFormat(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  }).format(new Date(value))
}
</script>

<style scoped>
.page-hero {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 2rem;
}

.page-hero > div:first-child {
  min-width: 0;
  max-width: 56rem;
}

.page-hero h1 {
  margin: 0.45rem 0 0.55rem;
}

.section-subtitle {
  max-width: 48rem;
  margin: 0;
}

.hero-actions {
  display: flex;
  flex: none;
  align-items: center;
  gap: 0.55rem;
  padding-top: 1.6rem;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.8rem;
}

.summary-card {
  min-width: 0;
}

.summary-card :deep(.card-body) {
  display: grid;
  gap: 0.45rem;
}

.attention-value {
  color: var(--warning);
}

.search-form {
  display: flex;
  align-items: flex-end;
  gap: 0.55rem;
  margin-top: 1.25rem;
}

.search-field {
  display: grid;
  flex: 1;
  min-width: 0;
  gap: 0.35rem;
}

.search-field--status {
  flex: 0 1 14rem;
}

.search-field > span {
  font-weight: 700;
}

.tournament-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 24rem), 1fr));
  gap: 0.9rem;
}

.tournament-card {
  min-width: 0;
}

.tournament-card :deep(.card-body) {
  display: grid;
  gap: 1rem;
}

.tournament-heading {
  min-width: 0;
}

.tournament-name {
  display: block;
  max-width: 100%;
  overflow: hidden;
  color: var(--foreground);
  font-size: var(--text-lg);
  font-weight: 800;
  text-overflow: ellipsis;
  text-decoration: none;
  white-space: nowrap;
}

.tournament-name:hover {
  text-decoration: underline;
}

.tournament-status {
  display: flex;
  gap: 10px;
}

.tournament-meta {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  grid-template-areas:
    'status status'
    'teams rounds'
    'active next'
    'deadline deadline';
  gap: 0;
  padding: 0.8rem;
  border-radius: 10px;
  background: var(--subtle);
}

.tournament-meta > div {
  display: grid;
  min-width: 0;
  gap: 0.3rem;
  padding: 0.55rem 0.75rem;
}

.tournament-meta > div:first-child {
  grid-area: status;
  border-bottom: 1px solid var(--border);
}

.tournament-meta > div:nth-child(2) {
  grid-area: teams;
  border-right: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}

.tournament-meta > div:nth-child(3) {
  grid-area: deadline;
}

.tournament-meta > div:nth-child(4) {
  grid-area: rounds;
  border-bottom: 1px solid var(--border);
}

.tournament-meta > div:nth-child(5) {
  grid-area: active;
  border-right: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}

.tournament-meta > div:nth-child(6) {
  grid-area: next;
  border-bottom: 1px solid var(--border);
}

.tournament-meta :deep(.badge) {
  justify-self: start;
  width: fit-content;
}

.tournament-meta strong {
  display: block;
  font-size: var(--text-sm);
  overflow-wrap: anywhere;
}

.tournament-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.45rem;
}

.action-menu {
  display: grid;
  gap: 0.2rem;
}

.menu-link {
  display: block;
  padding: 0.5rem 0.55rem;
  border-radius: 7px;
  color: var(--foreground);
  font-size: var(--text-sm);
  font-weight: 650;
  text-decoration: none;
}

.menu-link:hover,
.menu-link:focus-visible {
  background: var(--subtle);
  text-decoration: none;
  outline: none;
}

@media (max-width: 900px) {
  .page-hero {
    flex-direction: column;
    gap: 1rem;
  }

  .hero-actions {
    padding-top: 0;
  }

  .summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 620px) {
  .summary-grid,
  .tournament-meta {
    grid-template-columns: 1fr;
    grid-template-areas:
      'status'
      'teams'
      'deadline'
      'rounds'
      'active'
      'next';
  }

  .tournament-meta > div:nth-child(2),
  .tournament-meta > div:nth-child(4),
  .tournament-meta > div:nth-child(5) {
    border-right: 0;
  }

  .tournament-meta > div:not(:last-child) {
    border-bottom: 1px solid var(--border);
  }

  .tournament-meta > div:last-child {
    border-bottom: 0;
  }

  .search-form {
    align-items: stretch;
    flex-wrap: wrap;
  }

  .search-field {
    flex-basis: 100%;
  }
}
</style>
