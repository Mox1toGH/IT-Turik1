<template>
  <form class="tournament-form" novalidate @submit.prevent="$emit('submit')">
    <ui-card class="form-panel">
      <div class="basics-fields-grid">
        <label class="form-item">
          <span class="form-label">Tournament name</span>
          <ui-input
            id="tournamentName"
            :model-value="form.fields.value.name"
            @update:model-value="form.setFieldValue('name', $event)"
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
            :model-value="form.fields.value.description"
            @update:model-value="form.setFieldValue('description', $event)"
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
            id="maxTeams"
            :model-value="form.fields.value.max_teams"
            @update:model-value="form.setFieldValue('max_teams', $event)"
            min="2"
            :disabled="form.fields.value.max_teams_no_limit"
            :isInvalid="!!form.errors.value.max_teams"
            @blur="form.validateField('max_teams')"
          />
          <div class="limit-toggle">
            <span>No limit</span>
            <ui-switch
              :model-value="form.fields.value.max_teams_no_limit"
              @update:model-value="
                (value) => {
                  form.setFieldValue('max_teams_no_limit', value)
                  validateLimits()
                }
              "
              aria-label="No limit on teams"
            />
          </div>
          <small v-if="form.errors.value.max_teams" class="text-error">{{
            form.errors.value.max_teams
          }}</small>
        </div>
        <div class="form-item">
          <span class="form-label">Min team members</span>
          <ui-number-input
            id="minTeamMembers"
            :model-value="form.fields.value.min_team_members"
            @update:model-value="form.setFieldValue('min_team_members', $event)"
            min="2"
            :disabled="form.fields.value.min_team_members_no_limit"
            :isInvalid="!!form.errors.value.min_team_members"
            @blur="form.validateField('min_team_members')"
          />
          <div class="limit-toggle">
            <span>No minimum</span>
            <ui-switch
              :model-value="form.fields.value.min_team_members_no_limit"
              @update:model-value="
                (value) => {
                  form.setFieldValue('min_team_members_no_limit', value)
                  validateLimits()
                }
              "
              aria-label="No minimum team members"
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
              :model-value="form.fields.value.startDate"
              @update:model-value="form.setFieldValue('startDate', $event)"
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
              :model-value="form.fields.value.startTime"
              @update:model-value="form.setFieldValue('startTime', $event)"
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
              :model-value="form.fields.value.endDate"
              @update:model-value="form.setFieldValue('endDate', $event)"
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
              :model-value="form.fields.value.endTime"
              @update:model-value="form.setFieldValue('endTime', $event)"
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

defineProps<{
  pending: boolean
  pendingText: string
  submitText: string
}>()
const form = defineModel<UseFormReturn<TournamentFormFields>>('form', { required: true })
defineEmits<{ submit: [] }>()

function validateLimits() {
  form.value.validateField('max_teams')
  form.value.validateField('min_team_members')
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
