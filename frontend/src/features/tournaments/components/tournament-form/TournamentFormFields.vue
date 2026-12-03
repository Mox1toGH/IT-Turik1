<template>
  <form class="tournament-form" novalidate @submit.prevent="$emit('submit')">
    <ui-card class="form-panel">
      <div class="basics-fields-grid">
        <label class="form-item">
          <span class="form-label">Tournament name</span>
          <ui-input
            id="tournamentName"
            v-model="form.fields.value.name"
            placeholder="Enter tournament name"
            required
            :isInvalid="!!form.errors.value.name"
            @blur="form.validateField('name')"
          />
          <small v-if="form.errors.value.name" class="text-error">{{
            form.errors.value.name
          }}</small>
        </label>
        <label class="form-item description-field">
          <span class="form-label">Description</span>
          <ui-text-area
            id="tournamentDescription"
            v-model="form.fields.value.description"
            class="description-input"
            required
            :isInvalid="!!form.errors.value.description"
            @blur="form.validateField('description')"
          />
          <small v-if="form.errors.value.description" class="text-error">{{
            form.errors.value.description
          }}</small>
        </label>
      </div>
    </ui-card>

    <ui-card class="form-panel">
      <div class="settings-row">
        <div class="form-item">
          <span class="form-label">Max teams</span>
          <ui-number-input
            v-if="form.fields.value.max_teams !== null"
            id="maxTeams"
            v-model.number="form.fields.value.max_teams"
            min="2"
            :isInvalid="!!form.errors.value.max_teams"
            @blur="form.validateField('max_teams')"
          />
          <div class="limit-toggle">
            <span>No limit</span>
            <ui-switch
              :model-value="form.fields.value.max_teams === null"
              aria-label="No limit on teams"
              @update:model-value="toggleLimit('max_teams', $event)"
            />
          </div>
          <small v-if="form.errors.value.max_teams" class="text-error">{{
            form.errors.value.max_teams
          }}</small>
        </div>
        <div class="form-item">
          <span class="form-label">Min team members</span>
          <ui-number-input
            v-if="form.fields.value.min_team_members !== null"
            id="minTeamMembers"
            v-model.number="form.fields.value.min_team_members"
            min="2"
            :isInvalid="!!form.errors.value.min_team_members"
            @blur="form.validateField('min_team_members')"
          />
          <div class="limit-toggle">
            <span>No minimum</span>
            <ui-switch
              :model-value="form.fields.value.min_team_members === null"
              aria-label="No minimum team members"
              @update:model-value="toggleLimit('min_team_members', $event)"
            />
          </div>
          <small v-if="form.errors.value.min_team_members" class="text-error">{{
            form.errors.value.min_team_members
          }}</small>
        </div>
      </div>
    </ui-card>

    <ui-card class="form-panel">
      <div class="schedule-column">
        <div class="date-time-group">
          <label class="form-item date-part"
            ><span class="form-label">Start date</span
            ><ui-date-picker
              v-model="form.fields.value.startDate"
              :isInvalid="!!form.errors.value.startDate"
              required
              @blur="form.validateField('startDate')"
            /><small v-if="form.errors.value.startDate" class="text-error">{{
              form.errors.value.startDate
            }}</small></label
          >
          <label class="form-item time-part"
            ><span class="form-label">Time</span
            ><ui-time-picker
              v-model="form.fields.value.startTime"
              @blur="form.validateField('startTime')"
            /><small v-if="form.errors.value.startTime" class="text-error">{{
              form.errors.value.startTime
            }}</small></label
          >
        </div>
        <div class="date-time-group">
          <label class="form-item date-part"
            ><span class="form-label">End date</span
            ><ui-date-picker
              v-model="form.fields.value.endDate"
              :isInvalid="!!form.errors.value.endDate"
              required
              @blur="form.validateField('endDate')"
            /><small v-if="form.errors.value.endDate" class="text-error">{{
              form.errors.value.endDate
            }}</small></label
          >
          <label class="form-item time-part"
            ><span class="form-label">Time</span
            ><ui-time-picker
              v-model="form.fields.value.endTime"
              @blur="form.validateField('endTime')"
            /><small v-if="form.errors.value.endTime" class="text-error">{{
              form.errors.value.endTime
            }}</small></label
          >
        </div>
      </div>
    </ui-card>

    <div class="form-actions">
      <ui-button type="submit" size="lg" :disabled="pending">{{
        pending ? pendingText : submitText
      }}</ui-button>
    </div>
  </form>
</template>

<script setup lang="ts">
import UiButton from '@/components/ui/UiButton'
import UiCard from '@/components/ui/UiCard'
import UiDatePicker from '@/components/ui/UiDatePicker'
import UiInput from '@/components/ui/UiInput'
import UiNumberInput from '@/components/ui/UiNumberInput'
import UiSwitch from '@/components/ui/UiSwitch'
import UiTextArea from '@/components/ui/UiTextArea'
import UiTimePicker from '@/components/ui/UiTimePicker'
import type { UseFormReturn } from '@/composables/useForm'
import type { TournamentFormFields } from '../../composables/useTournamentForm'

const props = defineProps<{
  form: UseFormReturn<TournamentFormFields>
  pending: boolean
  pendingText: string
  submitText: string
}>()
defineEmits<{ submit: [] }>()

function toggleLimit(field: 'max_teams' | 'min_team_members', noLimit: boolean) {
  props.form.fields.value[field] = noLimit ? null : 2
  props.form.validateField(field)
  props.form.validateField('max_teams')
}
</script>

<style scoped>
.tournament-form {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  min-width: 0;
  width: 100%;
}
.form-actions {
  display: flex;
  justify-content: flex-end;
}
.form-panel {
  display: grid;
  gap: 1rem;
}
.limit-toggle {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  margin-top: 0.45rem;
  font-size: 0.85rem;
}
.basics-fields-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem;
  align-items: start;
}
.description-input {
  min-height: 190px;
  height: 100%;
}
.settings-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.8rem;
}
.schedule-column {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
.date-time-group {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 0.8rem;
}
@media (max-width: 760px) {
  .basics-fields-grid {
    grid-template-columns: 1fr;
  }
  .description-input {
    height: 150px;
    min-height: 150px;
  }
}
@media (max-width: 480px) {
  .settings-row,
  .date-time-group {
    grid-template-columns: 1fr;
  }
  .date-time-group {
    gap: 0.5rem;
  }
}
</style>
