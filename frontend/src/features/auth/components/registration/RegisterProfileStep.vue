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

    <div class="choice-group" role="group" aria-labelledby="gender-label">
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
        aria-label="Gender"
        :options="genderOptions"
      />
      <small v-if="form.errors.value.gender" class="text-error">{{
        form.errors.value.gender
      }}</small>
    </div>
  </div>
</template>

<script setup lang="ts">
import PhoneField from '@/components/shared/PhoneField.vue'
import UiInput from '@/components/ui/UiInput'
import UiRadioGroup from '@/components/ui/UiRadioGroup'
import type { UseFormReturn } from '@/composables/useForm'
import type { RegisterFormValues } from '../../types'

const form = defineModel<UseFormReturn<RegisterFormValues>>('form', { required: true })
const genderOptions = [
  { value: 'female', label: 'Female' },
  { value: 'male', label: 'Male' },
]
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
  padding: 0;
  border: 0;
}

</style>
