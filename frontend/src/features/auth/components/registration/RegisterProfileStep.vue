<template>
  <div class="register-fields">
    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Full name</span>
        <small class="form-hint">Your name helps teammates and organizers recognize you.</small>
      </div>
      <ui-input
        v-model="form.fields.value.full_name"
        autocomplete="name"
        placeholder="Jane Doe"
        required
        :is-invalid="!!form.errors.value.full_name"
        @blur="form.validateField('full_name')"
      />
      <small v-if="form.errors.value.full_name" class="text-error">{{
        form.errors.value.full_name
      }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Phone</span>
        <small class="form-hint"
          >We use this to contact you about your account or activities.</small
        >
      </div>
      <phone-field
        v-model="form.fields.value.phone"
        :is-invalid="!!form.errors.value.phone"
        @blur="form.validateField('phone')"
      />
      <small class="form-hint">Ukrainian number, e.g. +380 50 123 45 67.</small>
      <small v-if="form.errors.value.phone" class="text-error">{{ form.errors.value.phone }}</small>
    </label>

    <div class="form-item choice-group" role="group" aria-labelledby="gender-label">
      <div class="form-field-heading">
        <span id="gender-label" class="form-label">Gender</span>
        <small class="form-hint">
          Choose how you identify so we can address you appropriately.
        </small>
      </div>
      <ui-radio-group
        v-model="form.fields.value.gender"
        name="gender"
        required
        :is-invalid="!!form.errors.value.gender"
        aria-label="Gender"
        :options="genderOptions"
      />
      <small v-if="form.errors.value.gender" class="text-error">{{
        form.errors.value.gender
      }}</small>
    </div>

    <div class="form-item choice-group" role="group" aria-labelledby="school-grade-label">
      <div class="form-field-heading">
        <span id="school-grade-label" class="form-label">Your grade *</span>
        <small class="form-hint">Select your current school grade.</small>
      </div>
      <ui-radio-group
        v-model="form.fields.value.school_grade"
        name="school_grade"
        required
        aria-label="Your grade"
        :options="gradeOptions"
        :is-invalid="!!form.errors.value.school_grade"
      />
      <small v-if="form.errors.value.school_grade" class="text-error">{{
        form.errors.value.school_grade
      }}</small>
    </div>

    <fieldset class="form-item choice-group benefits-group">
      <div class="form-field-heading">
        <legend class="form-label">
          Do you or your family have any of these benefits? (List others under "Other".) *
        </legend>
        <small class="form-hint">Select all that apply. Choose "No benefits" on its own.</small>
      </div>
      <label v-for="option in benefitOptions" :key="option.value" class="benefit-option">
        <ui-checkbox
          :model-value="form.fields.value.benefits.includes(option.value)"
          :aria-label="option.label"
          :is-invalid="!!form.errors.value.benefits"
          @update:model-value="setBenefit(option.value, $event)"
        />
        <span>{{ option.label }}</span>
      </label>
      <label v-if="form.fields.value.benefits.includes('other')" class="form-item">
        <span class="form-label">Other benefits</span>
        <ui-input
          v-model="form.fields.value.benefits_other"
          maxlength="500"
          placeholder="Describe other benefits"
          :is-invalid="!!form.errors.value.benefits_other"
          @blur="form.validateField('benefits_other')"
        />
      </label>
      <small v-if="form.errors.value.benefits" class="text-error">{{
        form.errors.value.benefits
      }}</small>
      <small v-if="form.errors.value.benefits_other" class="text-error">{{
        form.errors.value.benefits_other
      }}</small>
    </fieldset>
  </div>
</template>

<script setup lang="ts">
import PhoneField from '@/components/shared/PhoneField.vue'
import UiInput from '@/components/ui/UiInput'
import UiRadioGroup from '@/components/ui/UiRadioGroup'
import UiCheckbox from '@/components/ui/UiCheckbox'
import type { UseFormReturn } from '@/composables/useForm'
import type { RegisterFormValues } from '../../types'
import { BenefitOptions, GradeOptions } from '@/schemas/auth.schema'

const form = defineModel<UseFormReturn<RegisterFormValues>>('form', { required: true })
const genderOptions = [
  { value: 'female', label: 'Female' },
  { value: 'male', label: 'Male' },
]
const gradeOptions = GradeOptions.map((grade) => ({ value: grade, label: grade }))
const benefitLabels: Record<(typeof BenefitOptions)[number], string> = {
  none: 'No benefits',
  large_family: 'Large family',
  low_income_family: 'Low-income family',
  single_parent: 'Single mother / single father',
  child_with_disability: 'Family raising a child with a disability',
  fallen_service_member_family: 'Family of a fallen (deceased) service member',
  military_combatant_family: 'Military family (combat veteran)',
  foster_family: "Foster family / family-type children's home",
  other: 'Other',
}
const benefitOptions = BenefitOptions.map((value) => ({ value, label: benefitLabels[value] }))

function setBenefit(value: (typeof BenefitOptions)[number], checked: boolean) {
  const selected = form.value.fields.value.benefits
  if (value === 'none' && checked) {
    form.value.fields.value.benefits = ['none']
    form.value.fields.value.benefits_other = ''
    return
  }
  const remaining = selected.filter((item) => item !== 'none' && item !== value)
  if (checked) remaining.push(value)
  form.value.fields.value.benefits = remaining
  if (value === 'other' && !checked) form.value.fields.value.benefits_other = ''
}
</script>

<style scoped>
.register-fields {
  display: flex;
  flex-direction: column;
  gap: 1.1rem;
}

.form-hint {
  margin: 0;
}

.choice-group {
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
  min-width: 0;
  margin: 0;
}

.benefit-option {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  cursor: pointer;
}
</style>
