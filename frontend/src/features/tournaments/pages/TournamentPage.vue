<template>
  <section class="tournament-detail-page page-shell">
    <ui-query-block :query="tournamentQuery" title="tournament">
      <TournamentHeroCard :tournament-id="id" />

      <div class="tournament-rule" aria-hidden="true"></div>

      <ui-tabs :items="tabItems" query-key="section">
        <template #information>
          <div id="tournament-participants" class="tournament-grid">
            <TournamentInfo :tournament-id="id" />
            <TournamentTeams :tournament-id="id" />
          </div>
        </template>

        <template v-if="canManageTournaments" #management>
          <TournamentManagement :tournament-id="id" />
        </template>

        <template #rounds>
          <div id="tournament-rounds">
            <TournamentRounds :tournament-id="id" :tournament="tournament" />
          </div>
        </template>

        <template #submissions>
          <div id="tournament-submissions">
            <template v-if="user">
              <TournamentSubmissions v-if="user?.role === 'team'" :tournament-id="id" />
              <JuryAssign
                v-else-if="canManageTournaments"
                :tournament-id="id"
                :tournament-status="tournament?.status ?? 'draft'"
              />
              <ui-card v-else>
                <p>Submissions are available for team members and tournament managers.</p>
              </ui-card>
            </template>
            <ui-card v-else-if="userQuery.isError.value">
              <p>Could not load your access level.</p>
            </ui-card>
          </div>
        </template>

        <template v-if="canManageTournaments" #jury-progress>
          <JuryProgress :tournament-id="id" />
        </template>

        <template #schedule>
          <div id="tournament-schedule">
            <TournamentSchedule
              :tournament-id="id"
              :tournament-status="tournament?.status ?? 'draft'"
            />
          </div>
        </template>

        <template #leaderboard>
          <TournamentLeaderboard :tournament-id="id" />
        </template>
      </ui-tabs>
    </ui-query-block>
  </section>
</template>

<script setup lang="ts">
import UiCard from '@/components/ui/UiCard'
import UiTabs, { type TabItem } from '@/components/ui/UiTabs'
import { UiQueryBlock } from '@/components/query'
import { useRoute } from 'vue-router'
import TournamentInfo from '../components/tournament/tabs/TournamentInfo.vue'
import TournamentTeams from '../components/tournament/tabs/TournamentTeams.vue'
import { computed } from 'vue'
import TournamentSchedule from '../components/tournament/tabs/TournamentSchedule.vue'
import TournamentRounds from '../components/tournament/tabs/TournamentRounds.vue'
import JuryAssign from '../components/tournament/tabs/tournament-submissions/JuryAssign.vue'
import TournamentSubmissions from '../components/tournament/tabs/TournamentSubmissions.vue'
import TournamentLeaderboard from '../components/tournament/tabs/TournamentLeaderboard.vue'
import JuryProgress from '../components/tournament/tabs/JuryProgress.vue'

import { useGetUserProfile } from '@/api/accounts/accounts'
import { useGetTournament } from '@/api/tournaments/tournaments'
import TournamentManagement from '../components/tournament/TournamentManagement.vue'
import TournamentHeroCard from '../components/tournament/TournamentHeroCard.vue'

const route = useRoute()

const id = Number(route.params.id)

const userQuery = useGetUserProfile()
const { data: user } = userQuery
const tournamentQuery = useGetTournament(id)
const { data: tournament } = tournamentQuery

const canManageTournaments = computed(
  () => user.value?.role === 'admin' || user.value?.role === 'organizer',
)
const canViewSubmissions = computed(() => canManageTournaments.value || user.value?.role === 'team')

const tabItems = computed<TabItem[]>(() => [
  { value: 'information', label: 'Information' },
  { value: 'rounds', label: 'Rounds' },
  { value: 'submissions', label: 'Submissions', disabled: !canViewSubmissions.value },
  ...(canManageTournaments.value ? [{ value: 'jury-progress', label: 'Jury progress' }] : []),
  { value: 'schedule', label: 'Schedule' },
  { value: 'leaderboard', label: 'Leaderboard' },
  ...(canManageTournaments.value ? [{ value: 'management', label: 'Management' }] : []),
])
</script>

<style scoped>
.tournament-detail-page {
  gap: 1.4rem;
}

.tournament-rule {
  height: 1px;
  margin: 0.7rem 0 0.9rem;
  background: var(--border);
}

.tournament-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(280px, 0.7fr);
  gap: 1rem;
  align-items: start;
}

@media (max-width: 810px) {
  .tournament-detail-page {
    padding: 1rem 1rem 2rem;
  }

  .tournament-grid {
    grid-template-columns: 1fr;
  }
}
</style>
