<template>
  <section class="stats-shell">
    <h2 class="stats-title">{{ sectionTitle }}</h2>
    <ui-query-block v-if="props.user && hasStats" :query="activeQuery">
      <template #error>
        <p class="error-text">Unable to load stats right now. Please try again.</p>
      </template>

      <ui-query-field>
        <template #skeleton>
          <div class="stats-grid">
            <div v-for="n in 6" :key="n" class="stats-card loading-card">
              <UiSkeleton variant="rect" height="16px" width="50%" />
              <UiSkeleton variant="rect" height="36px" width="70%" />
              <UiSkeleton variant="rect" height="120px" />
            </div>
          </div>
        </template>

        <AdminStats v-if="isAdmin && adminStats" :stats="adminStats" />
        <div v-else style="display: grid; gap: 0.75rem">
          <PlayerStats v-if="playerStats" :stats="playerStats" :current-team-to="currentTeamTo" />
          <ui-query-block v-if="isTeamActive" :query="teamQuery">
            <!-- Team stats are non-fatal: a failure must stay silent. -->
            <template #error />
            <ui-query-field>
              <template #skeleton>
                <UiSkeleton variant="rect" height="82px" />
              </template>
              <TeamStats v-if="isTeamRole && teamStats" :stats="teamStats" />
            </ui-query-field>
          </ui-query-block>
        </div>
      </ui-query-field>
    </ui-query-block>

    <div v-else-if="props.user" class="role-empty">
      <p>{{ roleSummary }}</p>
      <RouterLink :to="roleDestination">{{ roleAction }}</RouterLink>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { hasRole } from '@/shared/lib/permissions'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import PlayerStats from './PlayerStats.vue'
import TeamStats from './TeamStats.vue'
import AdminStats from './AdminStats.vue'
import './styles/stats.css'
import { useGetAdminStats, useGetPlayerStats, useGetTeamStats } from '@/api/stats/stats'
import type { UserSummary } from '@/shared/types/user'

type ProfileLike = UserSummary

interface Props {
  user?: ProfileLike | null
}

const props = defineProps<Props>()

const isAdmin = computed(() => Boolean(props.user?.is_staff))
const isTeamRole = computed(() => hasRole(props.user, 'team'))
const isOrganizer = computed(() => hasRole(props.user, 'organizer'))
const isJury = computed(() => hasRole(props.user, 'jury'))
const isPlayerActive = computed(() => !!props.user && isTeamRole.value && !isAdmin.value)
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
const firstTeamId = computed(() => props.user?.teams?.[0]?.id ?? 0)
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
  const matched = props.user?.teams?.find((team) => team.name === teamName)
  if (matched) return `/teams/${matched.id}`
  const fallbackId = props.user?.teams?.[0]?.id
  return fallbackId ? `/teams/${fallbackId}` : undefined
})
</script>

<style scoped>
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
