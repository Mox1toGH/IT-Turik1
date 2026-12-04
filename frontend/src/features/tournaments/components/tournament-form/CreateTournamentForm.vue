<template>
  <tournament-form-fields
    v-model:form="form"
    :pending="isPending"
    pending-text="Creating..."
    submit-text="Create tournament"
    @submit="handleSubmit"
  />
</template>

<script setup lang="ts">
import { shallowRef, unref } from 'vue'
import { useRouter } from 'vue-router'
import { useCreateTournament } from '@/api/tournaments/tournaments'
import { useForm } from '@/composables/useForm'
import { useNotification } from '@/composables/useNotification'
import { CreateTournamentSchema } from '@/schemas/tournaments.schema'
import TournamentFormFields from './TournamentFormFields.vue'
import {
  createTournamentFormDefaults,
  toTournamentPayload,
  type TournamentFormFields as TournamentFormValues,
} from '../../composables/useTournamentForm'

const router = useRouter()
const { showNotification } = useNotification()
const form = shallowRef(
  useForm<TournamentFormValues>(CreateTournamentSchema as never, createTournamentFormDefaults()),
)
const { mutate: createTournament, isPending } = useCreateTournament()

function handleSubmit() {
  const values = unref(form.value.fields)
  if (!form.value.validate()) return

  createTournament(
    { data: toTournamentPayload(values) },
    {
      onSuccess(tournament) {
        showNotification('Tournament created successfully.', 'success')
        void router.push(`/tournaments/${tournament.id}?section=rounds`)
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
