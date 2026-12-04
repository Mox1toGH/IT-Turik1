<template>
  <section class="page-shell statistics-page">
    <header class="statistics-hero">
      <div class="breadcrumb-label">
        <span>Workspace</span>
        <span aria-hidden="true">/</span>
        <span>Profile</span>
        <span aria-hidden="true">/</span>
        <span>Statistics</span>
      </div>
      <h1 class="text-4xl">{{ pageTitle }}</h1>
      <p class="section-subtitle text-base">
        {{ pageDescription }}
      </p>
    </header>

    <ui-query-block :query="userQuery" title="profile">
      <template #error>
        <p class="error-text">Unable to load statistics right now. Please try again.</p>
      </template>
      <ui-query-field>
        <template #skeleton>
          <div class="stats-skeleton" aria-label="Loading statistics">
            <ui-skeleton v-for="item in 6" :key="item" variant="rect" height="180px" />
          </div>
        </template>
        <template v-if="user">
          <section class="stats-shell">
            <ui-query-block v-if="hasStats" :query="activeQuery">
              <template #error>
                <p class="error-text">Unable to load stats right now. Please try again.</p>
              </template>

              <ui-query-field>
                <template #skeleton>
                  <div class="stats-grid">
                    <div v-for="n in 6" :key="n" class="stats-card loading-card">
                      <ui-skeleton variant="rect" height="16px" width="50%" />
                      <ui-skeleton variant="rect" height="36px" width="70%" />
                      <ui-skeleton variant="rect" height="120px" />
                    </div>
                  </div>
                </template>

                <div class="stats-results">
                  <PlayerStats
                    v-if="playerStats"
                    :stats="playerStats"
                    :current-team-to="currentTeamTo"
                  />
                  <ui-query-block v-if="isTeamActive" :query="teamQuery">
                    <template #error />
                    <ui-query-field>
                      <template #skeleton>
                        <ui-skeleton variant="rect" height="82px" />
                      </template>
                      <TeamStats v-if="isTeamRole && teamStats" :stats="teamStats" />
                    </ui-query-field>
                  </ui-query-block>
                </div>
              </ui-query-field>
            </ui-query-block>

            <div v-else class="role-empty">
              <p>{{ roleSummary }}</p>
              <RouterLink :to="roleDestination">{{ roleAction }}</RouterLink>
            </div>
          </section>
        </template>
      </ui-query-field>
    </ui-query-block>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { useGetUserProfile } from '@/api/accounts/accounts'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import { hasRole } from '@/shared/lib/permissions'
import { useGetPlayerStats, useGetTeamStats } from '@/api/stats/stats'
import PlayerStats from './statistics/components/PlayerStats.vue'
import TeamStats from './statistics/components/TeamStats.vue'
import '@/components/shared/statistics/stats.css'

const userQuery = useGetUserProfile()
const { data: user } = userQuery
const isAdmin = computed(() => hasRole(user.value, 'admin'))
const isTeamRole = computed(() => hasRole(user.value, 'team'))
const isOrganizer = computed(() => hasRole(user.value, 'organizer'))
const isPlayerActive = computed(() => !!user.value && isTeamRole.value)
const hasStats = computed(() => isTeamRole.value)

const roleSummary = computed(() => {
  if (isAdmin.value) return 'System statistics are available in the Admin section.'
  if (isOrganizer.value) return 'Manage tournaments, registrations, rounds, and submissions from your organizer workspace.'
  if (hasRole(user.value, 'jury')) return 'Participant statistics do not apply to jury accounts.'
  return 'Participant statistics are not available for this account.'
})
const roleDestination = computed(() => {
  if (isAdmin.value) return '/admin/statistics'
  if (isOrganizer.value) return '/organizer'
  if (hasRole(user.value, 'jury')) return '/evaluation'
  return '/profile'
})
const roleAction = computed(() => {
  if (isAdmin.value) return 'Open Admin statistics'
  if (isOrganizer.value) return 'Open organizer workspace'
  if (hasRole(user.value, 'jury')) return 'Open evaluations'
  return 'Open profile'
})
const firstTeamId = computed(() => user.value?.teams?.[0]?.id ?? 0)
const isTeamActive = computed(() => isTeamRole.value && firstTeamId.value > 0)

const playerQuery = useGetPlayerStats({ query: { enabled: isPlayerActive } })
const teamQuery = useGetTeamStats(firstTeamId, {
  query: { enabled: isTeamActive, retry: false },
})

const { data: playerStats } = playerQuery
const { data: teamStats } = teamQuery
const activeQuery = playerQuery
const currentTeamTo = computed(() => {
  const teamName = playerStats.value?.current_team_name
  if (!teamName) return undefined
  const matched = user.value?.teams?.find((team) => team.name === teamName)
  if (matched) return `/teams/${matched.id}`
  const fallbackId = user.value?.teams?.[0]?.id
  return fallbackId ? `/teams/${fallbackId}` : undefined
})

const pageTitle = computed(() => {
  if (isAdmin.value) return 'Admin statistics'
  if (user.value?.role === 'organizer') return 'Organizer workspace'
  if (user.value?.role === 'jury') return 'Jury workspace'
  return 'My statistics'
})
const pageDescription = computed(() => {
  if (user.value?.role === 'organizer') return 'Manage tournaments and review your organizer tools.'
  if (user.value?.role === 'jury') return 'Open your evaluation queue and schedule.'
  return 'A detailed view of your tournament and evaluation results.'
})
</script>

<style scoped>
.statistics-page {
  display: grid;
  gap: 1.25rem;
}

.statistics-hero h1 {
  margin: 0;
  color: var(--foreground);
  font-family: var(--font-display);
  font-weight: 800;
}

.breadcrumb-label {
  display: flex;
  gap: 0.6rem;
  margin-bottom: 0.65rem;
  color: var(--muted-foreground);
  font-size: var(--text-sm);
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.section-subtitle {
  margin: 0.45rem 0 0;
  color: var(--muted-foreground);
}

.stats-skeleton {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 0.75rem;
}

.error-text {
  color: var(--muted-foreground);
}

.stats-results {
  display: grid;
  gap: 0.75rem;
}

.role-empty {
  display: grid;
  justify-items: start;
  gap: 0.5rem;
  padding: 1rem;
  border: 1px solid var(--border);
  border-radius: 14px;
  background: var(--card);
}

.role-empty p {
  margin: 0;
  color: var(--muted-foreground);
}

.role-empty a {
  color: var(--primary);
  font-weight: 600;
}
</style>
