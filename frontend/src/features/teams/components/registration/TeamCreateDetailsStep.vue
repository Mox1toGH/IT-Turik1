<template>
  <div class="register-fields">
    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Team name</span>
        <small class="form-hint">Choose the name people will see when they find your team.</small>
      </div>
      <ui-input
        v-model="form.fields.value.name"
        :is-invalid="!!form.errors.value.name"
        required
        placeholder="Enter team name"
        @blur="form.validateField('name')"
      />
      <small v-if="form.errors.value.name" class="text-error">{{ form.errors.value.name }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Team email</span>
        <small class="form-hint"
          >Use an email the team organizers can access for important updates.</small
        >
      </div>
      <ui-input
        v-model="form.fields.value.email"
        :is-invalid="!!form.errors.value.email"
        type="email"
        required
        placeholder="team@example.com"
        @blur="form.validateField('email')"
      />
      <small v-if="form.errors.value.email" class="text-error">{{ form.errors.value.email }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Organization</span>
        <small class="form-hint"
          >Enter your school, organization, or community. This is optional.</small
        >
      </div>
      <ui-input
        v-model="form.fields.value.organization"
        :is-invalid="!!form.errors.value.organization"
        placeholder="School, company, or community"
        @blur="form.validateField('organization')"
      />
      <small v-if="form.errors.value.organization" class="text-error">{{
        form.errors.value.organization
      }}</small>
    </label>

    <fieldset class="form-item age-field">
      <div class="form-field-heading">
        <legend class="form-label">Team age category <span aria-hidden="true">*</span></legend>
        <small class="form-hint">Choose the category based on the ages of your team members.</small>
      </div>
      <ui-radio-group
        v-model="form.fields.value.age_category"
        name="age_category"
        aria-label="Team age category"
        required
        :options="ageCategoryOptions"
      />
      <small v-if="form.errors.value.age_category" class="text-error">{{
        form.errors.value.age_category
      }}</small>
    </fieldset>

    <div class="form-item toggle-field">
      <div class="form-field-heading">
        <span class="form-label">Team visibility</span>
        <small class="form-hint visibility-hint">{{ visibilityHint }}</small>
      </div>
      <div class="visibility-control">
        <span class="visibility-label">Private</span>
        <ui-switch
          v-model="form.fields.value.is_public"
          :aria-checked="form.fields.value.is_public ? 'true' : 'false'"
          :aria-label="`Team visibility: ${form.fields.value.is_public ? 'Public' : 'Private'}`"
          @blur="form.validateField('is_public')"
        />
        <span class="visibility-label">Public</span>
      </div>
      <small v-if="form.errors.value.is_public" class="text-error">{{
        form.errors.value.is_public
      }}</small>
    </div>
  </div>
</template>

<script setup lang="ts">
import UiInput from '@/components/ui/UiInput'
import UiRadioGroup from '@/components/ui/UiRadioGroup'
import UiSwitch from '@/components/ui/UiSwitch'
import type { useTeamCreateForm } from '../../composables/useTeamCreateForm'

type TeamCreateForm = ReturnType<typeof useTeamCreateForm>['form']
const form = defineModel<TeamCreateForm>('form', { required: true })

const ageCategoryOptions = [
  {
    value: 'younger',
    label: 'Younger category - participants aged 10-13',
  },
  {
    value: 'older',
    label: 'Older category - participants aged 14-17',
  },
]
const visibilityHint =
  'Public teams appear in discovery, so people can find your team and request to join.\nPrivate teams are hidden from listings and join by invitation.\nChoose public to recruit members, or private if your roster is set.'
</script>

<style scoped>
.register-fields {
  display: flex;
  flex-direction: column;
  gap: 1.1rem;
}
.age-field {
  display: grid;
  gap: 0.65rem;
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}
.toggle-field {
  display: grid;
  gap: 0.45rem;
  align-content: start;
}
.visibility-control {
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
  border: 1px solid var(--border);
  background: var(--subtle);
  padding: 0.75rem 0.85rem;
  border-radius: var(--radius-sm);
  min-height: 44px;
}
.visibility-label {
  font-size: 0.86rem;
  user-select: none;
}
.visibility-hint {
  white-space: pre-line;
}
</style>
