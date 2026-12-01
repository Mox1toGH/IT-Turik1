<template>
  <section class="preview-shell" aria-labelledby="stats-preview-title">
    <div class="preview-head">
      <h2 id="stats-preview-title">{{ previewTitle }}</h2>
      <RouterLink class="view-all" to="/profile/statistics">{{ previewAction }}</RouterLink>
    </div>

    <ui-query-block v-if="props.user && hasStats" :query="activeQuery">
      <template #error>
        <p class="preview-error">Unable to load stats preview right now.</p>
      </template>

      <ui-query-field>
        <template #skeleton>
          <div class="preview-grid">
            <ui-skeleton v-for="n in 4" :key="n" variant="rect" height="82px" />
          </div>
        </template>
        <div class="preview-grid">
          <ui-card v-for="item in cards" :key="item.label" class="preview-item">
            <p class="label">{{ item.label }}</p>
            <p class="value">
              <RouterLink v-if="item.to" :to="item.to">{{ item.value }}</RouterLink>
              <span v-else>{{ item.value }}</span>
            </p>
          </ui-card>
        </div>
      </ui-query-field>
    </ui-query-block>

    <div v-else-if="props.user" class="role-preview">
      <p>{{ roleSummary }}</p>
      <div class="preview-grid">
        <ui-card v-for="item in cards" :key="item.label" class="preview-item">
          <p class="label">{{ item.label }}</p>
          <p class="value">
            <RouterLink v-if="item.to" :to="item.to">{{ item.value }}</RouterLink>
            <span v-else>{{ item.value }}</span>
          </p>
        </ui-card>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { hasRole } from '@/shared/lib/permissions'
import { RouterLink } from 'vue-router'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import { useGetAdminStats, useGetPlayerStats, useGetTeamStats } from '@/api/stats/stats'
import UiCard from '../ui/UiCard'
import type { UserRole } from '@/shared/types/user'

type TeamRef = { id: number; name: string }
type ProfileLike = {
  role?: UserRole
  is_staff?: boolean
  readonly teams?: readonly TeamRef[]
}

interface Props {
  user?: ProfileLike | null
}

const props = defineProps<Props>()

const isStaff = computed(() => !!props.user?.is_staff)
const isTeamRole = computed(() => hasRole(props.user, 'team'))
const isPlayerActive = computed(() => !!props.user && isTeamRole.value && !isStaff.value)
const hasStats = computed(() => isStaff.value || isTeamRole.value)
const isOrganizer = computed(() => hasRole(props.user, 'organizer'))
const isJury = computed(() => hasRole(props.user, 'jury'))
const previewTitle = computed(() => {
  if (isOrganizer.value) return 'Organizer workspace'
  if (isJury.value) return 'Jury workspace'
  return 'Statistics'
})
const previewAction = computed(() => (hasStats.value ? 'View full stats' : 'Open workspace'))
const roleSummary = computed(() => {
  if (isOrganizer.value) return 'Open your tournament management and news tools.'
  return 'Open your evaluation queue and upcoming events.'
})
const firstTeamId = computed(() => props.user?.teams?.[0]?.id ?? 0)
const isTeamActive = computed(() => isTeamRole.value && firstTeamId.value > 0)

const adminQuery = useGetAdminStats({ query: { enabled: isStaff } })
const playerQuery = useGetPlayerStats({ query: { enabled: isPlayerActive } })
const teamQuery = useGetTeamStats(firstTeamId, {
  query: { enabled: isTeamActive, retry: false },
})

const { data: adminStats } = adminQuery
const { data: playerStats } = playerQuery
const { data: teamStats } = teamQuery

const activeQuery = computed(() => (isStaff.value ? adminQuery : playerQuery))

const cards = computed(() => {
  if (props.user?.is_staff) {
    return [
      { label: 'Total users', value: String(adminStats.value?.total_users ?? 0), to: undefined },
      {
        label: 'Total tournaments',
        value: String(adminStats.value?.total_tournaments ?? 0),
        to: undefined,
      },
      {
        label: 'Active tournaments',
        value: String(adminStats.value?.active_tournaments ?? 0),
        to: undefined,
      },
      {
        label: 'New this week',
        value: String(adminStats.value?.new_registrations_last_7_days ?? 0),
        to: undefined,
      },
    ]
  }

  if (isOrganizer.value) {
    return [
      { label: 'Tournament management', value: 'Manage tournaments', to: '/tournaments' },
      { label: 'News', value: 'Create news', to: '/news' },
    ]
  }

  if (isJury.value) {
    return [
      { label: 'Jury work', value: 'Open evaluations', to: '/evaluation' },
      { label: 'Schedule', value: 'View calendar', to: '/calendar' },
    ]
  }

  const currentTeamName = playerStats.value?.current_team_name
  const currentTeam =
    props.user?.teams?.find((team) => team.name === currentTeamName) ?? props.user?.teams?.[0]

  const base = [
    {
      label: 'Win rate',
      value: `${(playerStats.value?.win_rate ?? 0).toFixed(2)}%`,
      to: undefined,
    },
    {
      label: 'Total tournaments',
      value: String(playerStats.value?.total_tournaments ?? 0),
      to: undefined,
    },
    {
      label: 'Average score',
      value:
        playerStats.value?.evaluation_count
          ? playerStats.value.average_evaluation_score.toFixed(2)
          : 'No evaluations',
      to: undefined,
    },
    {
      label: 'Current team',
      value: playerStats.value?.current_team_name || 'No team',
      to: currentTeam ? `/teams/${currentTeam.id}` : undefined,
    },
  ]

  if (hasRole(props.user, 'team')) {
    return [
      ...base,
      {
        label: 'Active members',
        value: String(teamStats.value?.active_members_count ?? 0),
        to: undefined,
      },
    ]
  }

  return base
})
</script>

<style scoped>
.preview-shell {
  display: grid;
  gap: 0.7rem;
}

.preview-head h2 {
  margin: 0;
  font-family: var(--font-display);
}

.preview-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}

.view-all {
  color: var(--primary);
  font-size: var(--text-sm);
  font-weight: 600;
  text-decoration: none;
}

.view-all:hover {
  text-decoration: underline;
}

.preview-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.6rem;
}

.label {
  margin: 0;
  font-size: 0.8rem;
  color: var(--muted-foreground);
}

.value {
  margin: 0.35rem 0 0;
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--foreground);
}

.value-link:hover {
  text-decoration: underline;
}

.preview-error {
  margin: 0;
  color: var(--muted-foreground);
}

.role-preview {
  display: grid;
  gap: 0.65rem;
}

.role-preview > p {
  margin: 0;
  color: var(--muted-foreground);
  font-size: var(--text-sm);
}

@media (max-width: 900px) {
  .preview-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
