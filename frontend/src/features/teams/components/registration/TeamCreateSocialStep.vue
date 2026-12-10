<template>
  <div class="register-fields">
    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Discord</span>
        <small class="form-hint"
          >Add your team's Discord username so people can contact you there.</small
        >
      </div>
      <ui-input
        v-model="form.fields.value.contact_discord"
        :is-invalid="!!form.errors.value.contact_discord"
        placeholder="team.username"
        title="Discord username: 2-32 characters, letters/digits/._ with optional #1234"
        @blur="form.validateField('contact_discord')"
      />
      <small v-if="form.errors.value.contact_discord" class="text-error">{{
        form.errors.value.contact_discord
      }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Telegram</span>
        <small class="form-hint">Enter your team's Telegram username, with @ if you prefer.</small>
      </div>
      <ui-input
        v-model="form.fields.value.contact_telegram"
        :is-invalid="!!form.errors.value.contact_telegram"
        placeholder="@team_username"
        title="Telegram username: 5-32 characters, start with a letter, letters/digits/_"
        @blur="form.validateField('contact_telegram')"
      />
      <small v-if="form.errors.value.contact_telegram" class="text-error">{{
        form.errors.value.contact_telegram
      }}</small>
    </label>
    <small class="form-hint"
      >Add at least one social contact so participants and organizers can reach your team.</small
    >
    <small
      v-if="
        form.errors.value.contact_telegram &&
        !form.fields.value.contact_telegram &&
        !form.fields.value.contact_discord
      "
      class="text-error"
      >{{ form.errors.value.contact_telegram }}</small
    >
  </div>
</template>

<script setup lang="ts">
import UiInput from '@/components/ui/UiInput'
import type { useTeamCreateForm } from '../../composables/useTeamCreateForm'

type TeamCreateForm = ReturnType<typeof useTeamCreateForm>['form']
const form = defineModel<TeamCreateForm>('form', { required: true })
</script>

<style scoped>
.register-fields {
  display: flex;
  flex-direction: column;
  gap: 1.1rem;
}
</style>
