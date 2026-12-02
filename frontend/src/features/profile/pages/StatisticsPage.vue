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
            <h2 class="stats-title">{{ sectionTitle }}</h2>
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

                <AdminStats v-if="isAdmin && adminStats" :stats="adminStats" />
                <div v-else class="stats-results">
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
import { useGetAdminStats, useGetPlayerStats, useGetTeamStats } from '@/api/stats/stats'
import AdminStats from './statistics/components/AdminStats.vue'
import PlayerStats from './statistics/components/PlayerStats.vue'
import TeamStats from './statistics/components/TeamStats.vue'
import './statistics/components/styles/stats.css'

const userQuery = useGetUserProfile()
const { data: user } = userQuery
const isAdmin = computed(() => Boolean(user.value?.is_staff))
const isTeamRole = computed(() => hasRole(user.value, 'team'))
const isOrganizer = computed(() => hasRole(user.value, 'organizer'))
const isJury = computed(() => hasRole(user.value, 'jury'))
const isPlayerActive = computed(() => !!user.value && isTeamRole.value && !isAdmin.value)
const hasStats = computed(() => isAdmin.value || isTeamRole.value)
const sectionTitle = computed(() => {
  if (isAdmin.value) return 'System Stats'
  if (isOrganizer.value) return 'Organizer workspace'
  if (isJury.value) return 'Jury workspace'
  return 'My stats'
})
const roleSummary = computed(() =>
  isOrganizer.value
    ? 'Participant statistics do not apply to organizer accounts.'
    : 'Participant statistics do not apply to jury accounts.',
)
const roleDestination = computed(() => (isOrganizer.value ? '/tournaments' : '/evaluation'))
const roleAction = computed(() => (isOrganizer.value ? 'Manage tournaments' : 'Open evaluations'))
const firstTeamId = computed(() => user.value?.teams?.[0]?.id ?? 0)
const isTeamActive = computed(() => isTeamRole.value && firstTeamId.value > 0)

const adminQuery = useGetAdminStats({ query: { enabled: isAdmin } })
const playerQuery = useGetPlayerStats({ query: { enabled: isPlayerActive } })
const teamQuery = useGetTeamStats(firstTeamId, {
  query: { enabled: isTeamActive, retry: false },
})

const { data: adminStats } = adminQuery
const { data: playerStats } = playerQuery
const { data: teamStats } = teamQuery
const activeQuery = computed(() => (isAdmin.value ? adminQuery : playerQuery))
const currentTeamTo = computed(() => {
  const teamName = playerStats.value?.current_team_name
  if (!teamName) return undefined
  const matched = user.value?.teams?.find((team) => team.name === teamName)
  if (matched) return `/teams/${matched.id}`
  const fallbackId = user.value?.teams?.[0]?.id
  return fallbackId ? `/teams/${fallbackId}` : undefined
})

const pageTitle = computed(() => {
  if (user.value?.is_staff) return 'System statistics'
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
