<template>
  <section class="page-shell teams-detail-page">
    <team-header :team="team" :loading="isInfoLoading" />

    <div class="teams-rule" aria-hidden="true"></div>

    <ui-tabs :items="tabItems" query-key="tab">
      <template #overview>
        <div class="overview-grid">
          <team-base-info
            :team="team"
            :query="teamQuery"
            :is-captain="isCaptain"
            @leave="router.push('/teams')"
          />

        </div>
      </template>

      <template #members>
        <div :id="`team-members-workspace-${teamId}`" class="members-workspace">
          <ui-input
            v-model="searchInput"
            placeholder="Search by username or email"
            :disabled="isInfoLoading"
          />

          <team-members
            :team="team"
            :user="user"
            :members="members"
            :query="membersQuery"
            :search-filter="searchInput"
            :is-captain="isCaptain"
          />

          <template v-if="isCaptain && !isInfoLoading">
            <team-join-requests
              :team-id="teamId"
              :search-filter="searchInput"
              :is-captain="isCaptain"
            />
            <team-invitations
              :team-id="teamId"
              :search-filter="searchInput"
              :is-captain="isCaptain"
            />
          </template>
        </div>
      </template>

      <template v-if="activeTournament" #tournaments>
        <ui-card class="active-tournament-card">
          <template #header>
            <div class="panel-header">
              <span class="step-marker">Live</span>
              <div>
                <p class="section-eyebrow">Active tournament</p>
                <h2>Tournament dashboard</h2>
              </div>
            </div>
          </template>

          <div class="active-tournament">
            <div class="active-tournament-info">
              <p class="text-muted">Tournament name:</p>
              <p class="active-tournament-name">
                <ui-truncate :text="activeTournament.name" />
              </p>
            </div>

            <div class="active-tournament-info">
              <p class="text-muted">Start date:</p>
              <p>{{ formatDate(activeTournament.start_date, { showHours: true }) }}</p>
            </div>

            <div class="active-tournament-info">
              <p class="text-muted">Status:</p>
              <ui-badge variant="primary" class="active-tournament-badge">{{
                activeTournament.status
              }}</ui-badge>
            </div>
          </div>

          <template #footer>
            <ui-button
              asLink
              size="sm"
              class="active-tournament-link"
              :to="`/tournaments/${activeTournament.id}`"
              >Go to tournament dashboard</ui-button
            >
          </template>
        </ui-card>
      </template>

      <template v-if="isCaptain" #settings>
        <ui-query-block :query="teamQuery">
          <ui-query-field>
            <template #skeleton>
              <ui-skeleton variant="rect" width="100%" height="72px" />
            </template>
            <team-manage-zone
              :team="team"
              :loading="isInfoLoading"
              :is-captain="isCaptain"
              @update-team="handleTeamVisibilityUpdate"
            />
          </ui-query-field>
        </ui-query-block>
      </template>
    </ui-tabs>

  </section>
</template>

<script setup lang="ts">
import UiCard from '@/components/ui/UiCard'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import UiSkeleton from '@/components/ui/UiSkeleton'
import UiTabs, { type TabItem } from '@/components/ui/UiTabs'
import UiTruncate from '@/components/ui/UiTruncate'
import TeamHeader from '../components/team-detail/TeamHeader.vue'
import TeamBaseInfo from '../components/team-detail/TeamBaseInfo.vue'
import TeamMembers from '../components/team-detail/TeamMembers.vue'
import TeamManageZone from '../components/team-detail/TeamManageZone.vue'
import TeamJoinRequests from '../components/team-detail/TeamJoinRequests.vue'
import TeamInvitations from '../components/team-detail/TeamInvitations.vue'
import { useRoute, useRouter } from 'vue-router'
import { computed, ref } from 'vue'
import UiInput from '@/components/ui/UiInput'
import { formatDate } from '@/lib/date'
import { useGetUserProfile } from '@/api/accounts/accounts'
import { useGetTeam, useListTeamMembers } from '@/api/teams/teams'
import { useGetTeamActiveTournament } from '@/api/tournaments/tournaments'

const router = useRouter()
const route = useRoute()
const teamId = Number(route.params.id)

const searchInput = ref('')
const { data: user } = useGetUserProfile()
const teamQuery = useGetTeam(teamId)
const { data: team, isLoading: isInfoLoading } = teamQuery
const membersQuery = useListTeamMembers(teamId, {
  query: {
    enabled: computed(
      () => !!team.value && route.query.tab === 'members' && !team.value.is_invited,
    ),
  },
})
const { data: members } = membersQuery

const { data: activeTournament } = useGetTeamActiveTournament(
  { team_id: teamId },
  {
    query: { enabled: team.value?.is_in_active_tournament },
  },
)

const isCaptain = computed(() => team.value?.captain_id === user.value?.id)

function handleTeamVisibilityUpdate(isPublic: boolean) {
  if (team.value) team.value.is_public = isPublic
}

const tabItems = computed<TabItem[]>(() => {
  const items: TabItem[] = [{ value: 'overview', label: 'Overview' }]
  if (!team.value?.is_invited) items.push({ value: 'members', label: 'Members' })
  if (activeTournament.value) items.push({ value: 'tournaments', label: 'Tournaments' })
  if (isCaptain.value) items.push({ value: 'settings', label: 'Manage team' })
  return items
})
</script>

<style scoped>
.teams-detail-page {
  grid-template-columns: minmax(0, 1fr);
  min-width: 0;
  gap: 1.4rem;
}

.teams-detail-page > *,
.overview-grid > * {
  min-width: 0;
}

.teams-rule {
  height: 1px;
  margin: 0.7rem 0 0.9rem;
  background: var(--border);
}

.overview-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.3fr) minmax(260px, 0.85fr);
  gap: 1rem;
  align-items: start;
}

@media (max-width: 900px) {
  .overview-grid {
    grid-template-columns: 1fr;
  }
}

.active-tournament-card.card {
  gap: 1rem;
  border-color: var(--border);
}

.active-tournament {
  display: flex;
  align-items: center;
  border-radius: var(--radius-sm);
  overflow: hidden;
}

.active-tournament-info {
  display: flex;
  flex-direction: column;
  gap: 5px;
  flex: 1;
  height: 100%;
  min-width: 0;
  padding: 0.95rem 1.1rem;
  background: var(--subtle);
}

.active-tournament-info:not(:last-child) {
  border-right: 1px solid var(--border);
}

.active-tournament-name {
  margin: 0;
  min-width: 0;
}

.active-tournament-badge,
.active-tournament-link {
  width: max-content;
}

.members-workspace {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

@media (max-width: 720px) {
  .teams-detail-page {
    padding: 1rem 1rem 2rem;
  }
}

@media (max-width: 640px) {
  .active-tournament {
    flex-direction: column;
    align-items: stretch;
    border: 0;
    border-radius: 0;
    overflow: visible;
  }

  .active-tournament-info {
    padding: 0.85rem;
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
  }
}
</style>
