<template>
  <ui-card class="panel form-panel">
    <form class="edit-form" novalidate @submit.prevent="handleSubmit">
      <section class="form-section-grid identity-section">
        <label class="form-item">
          <p class="form-label">Team name</p>
          <ui-input
            v-model="form.fields.value.name"
            required
            :disabled="isSavingChanges"
            :isInvalid="!!form.errors.value.name"
            style="width: 100%"
            @blur="form.validateField('name')"
          /><small v-if="form.errors.value.name" class="text-error">{{
            form.errors.value.name
          }}</small>
        </label>

        <label class="form-item">
          <p class="form-label">Team email</p>
          <ui-input
            v-model="form.fields.value.email"
            type="email"
            required
            :disabled="isSavingChanges"
            :isInvalid="!!form.errors.value.email"
            style="width: 100%"
            @blur="form.validateField('email')"
          /><small v-if="form.errors.value.email" class="text-error">{{
            form.errors.value.email
          }}</small>
        </label>

        <label class="form-item">
          <p class="form-label">Organization</p>
          <ui-input
            v-model="form.fields.value.organization"
            :disabled="isSavingChanges"
            :isInvalid="!!form.errors.value.organization"
            style="width: 100%"
            @blur="form.validateField('organization')"
          /><small v-if="form.errors.value.organization" class="text-error">{{
            form.errors.value.organization
          }}</small>
        </label>
      </section>

      <section class="form-section-grid contact-section">
        <label class="form-item">
          <p class="form-label">Telegram</p>
          <ui-input
            v-model="form.fields.value.contact_telegram"
            title="Telegram username: 5-32 characters, start with a letter, letters/digits/_"
            :disabled="isSavingChanges"
            :isInvalid="!!form.errors.value.contact_telegram"
            style="width: 100%"
            @blur="form.validateField('contact_telegram')"
          /><small v-if="form.errors.value.contact_telegram" class="text-error">{{
            form.errors.value.contact_telegram
          }}</small>
        </label>

        <label class="form-item">
          <p class="form-label">Discord</p>
          <ui-input
            v-model="form.fields.value.contact_discord"
            title="Discord username: 2-32 characters, letters/digits/._ with optional #1234"
            :disabled="isSavingChanges"
            :isInvalid="!!form.errors.value.contact_discord"
            style="width: 100%"
            @blur="form.validateField('contact_discord')"
          /><small v-if="form.errors.value.contact_discord" class="text-error">{{
            form.errors.value.contact_discord
          }}</small>
        </label>
      </section>

      <div class="form-actions">
        <ui-button type="submit" size="lg" :disabled="isSavingChanges || props.loading">
          <LoaderCircle class="animate-spin" v-if="isSavingChanges" />
          Save changes
        </ui-button>
        <ui-button
          asLink
          variant="secondary"
          size="lg"
          :to="`/teams/${team?.id}`"
          :disabled="props.loading"
          >Cancel</ui-button
        >
      </div>
    </form>
  </ui-card>
</template>

<script setup lang="ts">
import UiButton from '@/components/ui/UiButton'
import UiCard from '@/components/ui/UiCard'
import UiInput from '@/components/ui/UiInput'
import { useNotification } from '@/composables/useNotification'
import { LoaderCircle } from 'lucide-vue-next'
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useForm } from '@/composables/useForm'
import { EditTeamSchema } from '@/schemas/teams.schema'
import { useUpdateTeam } from '@/api/teams/teams'
import type { Team } from '@/features/teams/types'

interface Props {
  team?: Team
  loading: boolean
}

const props = defineProps<Props>()
const router = useRouter()
const { showNotification } = useNotification()

const form = useForm(EditTeamSchema, {
  name: props.team?.name ?? '',
  email: props.team?.email ?? '',
  organization: props.team?.organization ?? '',
  contact_telegram: props.team?.contact_telegram ?? '',
  contact_discord: props.team?.contact_discord ?? '',
})

const isSavingChanges = ref(false)

const { mutate: updateTeam } = useUpdateTeam()

const handleSubmit = () => {
  if (!props.team || !form.validate()) return
  isSavingChanges.value = true

  updateTeam(
    { pk: props.team.id, data: form.fields.value },
    {
      onSuccess: () => {
        showNotification('Team updated successfully.', 'success')
        router.push(`/teams/${props.team?.id}`)
      },
      onError: (error) => {
        showNotification(error.message, 'error')
      },
      onSettled: () => {
        isSavingChanges.value = false
      },
    },
  )
}
</script>

<style scoped>
.access-badge {
  margin-left: auto;
  white-space: nowrap;
}

.edit-form {
  display: flex;
  flex-direction: column;
  gap: 1.15rem;
}

.form-section-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem;
}

.form-section-grid + .form-section-grid {
  padding-top: 1.15rem;
  border-top: 1px solid var(--border);
}

.form-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 0.1rem;
  border-top: 1px solid var(--border);
  padding-top: 1rem;
}

@media (max-width: 760px) {
  .access-badge {
    margin-left: 0;
  }

  .form-section-grid {
    grid-template-columns: 1fr;
  }

  .form-actions {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
