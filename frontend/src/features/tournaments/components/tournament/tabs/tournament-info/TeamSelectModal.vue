<template>
  <ui-modal v-model="isOpen">
    <template #title>
      <h3>Select team</h3>
    </template>

    <ui-input v-model="search" type="text" placeholder="Search teams..." autocomplete="off" />

    <ui-query-block :query="teamsQuery" title="teams">
      <ui-query-field>
        <template #skeleton>
          <div class="team-loading">
            <LoaderCircle class="animate-spin" />
          </div>
        </template>

        <template #default>
          <ui-empty-card
            v-if="isEmpty"
            :message="teams?.items.length ? 'No teams match your search.' : 'No eligible teams found.'"
          />
          <ul v-else class="team-list">
            <li
              v-for="team in filteredTeams"
              :key="team.id"
            >
              <button
                class="team-item"
                type="button"
                :disabled="isPending"
                @click="handleJoin(team.id)"
              >
                <span class="team-name">{{ team.name }}</span>
                <ui-badge>{{ team.members_count }}</ui-badge>
              </button>
            </li>
          </ul>
        </template>
      </ui-query-field>
    </ui-query-block>
  </ui-modal>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import UiModal from '@/components/ui/UiModal'
import UiBadge from '@/components/ui/UiBadge'
import UiInput from '@/components/ui/UiInput'
import UiEmptyCard from '@/components/ui/UiEmptyCard'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import { LoaderCircle } from 'lucide-vue-next'
import { useNotification } from '@/composables/useNotification'
import {
  useListEligibleTeamsForTournament,
  useRegisterTeamForTournament,
} from '@/api/tournaments/tournaments'

const props = defineProps<{ tournamentId: number }>()
const isOpen = defineModel<boolean>({ default: false })

const { showNotification } = useNotification()
const search = ref('')

const teamsQuery = useListEligibleTeamsForTournament(props.tournamentId)
const { data: teams } = teamsQuery
const { mutate: register, isPending } = useRegisterTeamForTournament()

const filteredTeams = computed(() => {
  const query = search.value.trim().toLowerCase()
  const all = teams.value?.items ?? []
  if (!query) return all
  return all.filter((team) => team.name.toLowerCase().includes(query))
})

const isEmpty = computed(() => filteredTeams.value.length === 0)

watch(isOpen, (val) => {
  if (!val) search.value = ''
})

function handleJoin(teamId: number) {
  if (isPending.value) return
  register(
    { id: props.tournamentId, data: { team_id: teamId } },
    {
      onSuccess: () => (isOpen.value = false),
      onError: (error) => showNotification(error?.message, 'error'),
    },
  )
}
</script>

<style scoped>
.team-loading {
  display: flex;
  justify-content: center;
  padding: 1.5rem;
}

.team-list {
  list-style: none;
  background: var(--subtle);
  padding: 0;
  border-radius: var(--radius);
  max-height: 400px;
  overflow-y: auto;
}

.team-item {
  display: flex;
  width: 100%;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.55rem 0.75rem;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: inherit;
  text-align: left;
  cursor: pointer;
  transition: background 0.1s ease;
}

.team-item:hover:not(:disabled) {
  background: var(--hover);
}

.team-item:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.team-name {
  font-size: 0.875rem;
}

</style>
