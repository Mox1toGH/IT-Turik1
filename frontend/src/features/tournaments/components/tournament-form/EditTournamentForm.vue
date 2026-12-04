<template>
  <ui-query-block :query="tournamentQuery" title="tournament">
    <ui-query-field :loading="tournamentQuery.isPending.value">
      <template #skeleton>
        <div class="form-skeleton">
          <ui-skeleton variant="rect" height="220px" />
          <ui-skeleton variant="rect" height="140px" />
          <ui-skeleton variant="rect" height="200px" />
        </div>
      </template>
      <tournament-form-fields
        v-model:form="form"
        :pending="isPending"
        pending-text="Saving..."
        submit-text="Save changes"
        @submit="handleSubmit"
      />
    </ui-query-field>
  </ui-query-block>
</template>

<script setup lang="ts">
import { computed, ref, shallowRef, unref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useGetTournament, useUpdateTournament } from '@/api/tournaments/tournaments'
import { UiQueryBlock, UiQueryField } from '@/components/query'
import UiSkeleton from '@/components/ui/UiSkeleton'
import { useForm } from '@/composables/useForm'
import { useNotification } from '@/composables/useNotification'
import { CreateTournamentSchema } from '@/schemas/tournaments.schema'
import TournamentFormFields from './TournamentFormFields.vue'
import {
  createTournamentFormDefaults,
  toTime,
  toTournamentUpdatePayload,
  type TournamentFormFields as TournamentFormValues,
} from '../../composables/useTournamentForm'

const props = defineProps<{ tournamentId: number }>()
const router = useRouter()
const { showNotification } = useNotification()
const form = shallowRef(
  useForm<TournamentFormValues>(CreateTournamentSchema as never, createTournamentFormDefaults()),
)
const tournamentQuery = useGetTournament(computed(() => props.tournamentId))
const { data: tournament } = tournamentQuery
const editInitialValues = ref<TournamentFormValues | null>(null)
const { mutate: updateTournament, isPending } = useUpdateTournament()

watch(
  tournament,
  (value) => {
    if (!value) return
    const values: TournamentFormValues = {
      name: value.name,
      description: value.description,
      startDate: new Date(value.start_date),
      startTime: toTime(value.start_date),
      endDate: new Date(value.end_date),
      endTime: toTime(value.end_date),
      max_teams: value.max_teams ?? 2,
      max_teams_no_limit: value.max_teams == null,
      min_team_members: value.min_team_members ?? 2,
      min_team_members_no_limit: value.min_team_members == null,
    }
    form.value.hydrate(values)
    editInitialValues.value = structuredClone(values)
  },
  { immediate: true },
)

function handleSubmit() {
  const values = unref(form.value.fields)
  if (!form.value.validate()) return

  const data = toTournamentUpdatePayload(values, editInitialValues.value ?? values)
  if (Object.keys(data).length === 0) return

  updateTournament(
    { id: props.tournamentId, data },
    {
      onSuccess() {
        showNotification('Tournament updated successfully.', 'success')
        void router.push(`/tournaments/${props.tournamentId}`)
      },
      onError(error) {
        for (const [field, messages] of Object.entries(error?.details ?? {})) {
          form.value.setError(
            field,
            Array.isArray(messages) ? (messages[0] ?? 'Invalid value') : messages,
          )
        }
        showNotification(error.message, 'error')
      },
    },
  )
}
</script>

<style scoped>
.form-skeleton {
  display: grid;
  gap: 1.25rem;
  width: 100%;
}
</style>
