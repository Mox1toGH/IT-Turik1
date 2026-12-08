<template>
  <div class="register-fields">
    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">City</span>
        <small class="form-hint">
          Your city helps us understand where our participants are based.
        </small>
      </div>
      <ui-input
        v-model="form.fields.value.city"
        autocomplete="address-level2"
        placeholder="Kyiv"
        required
        :is-invalid="!!form.errors.value.city"
        @blur="form.validateField('city')"
      />
      <small v-if="form.errors.value.city" class="text-error">{{ form.errors.value.city }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Full school name</span>
        <small class="form-hint">
          Enter your school’s complete official name without abbreviations.
        </small>
      </div>
      <ui-input
        v-model="form.fields.value.school_name"
        autocomplete="organization"
        placeholder="Full official school name"
        required
        :is-invalid="!!form.errors.value.school_name"
        @blur="form.validateField('school_name')"
      />
      <small v-if="form.errors.value.school_name" class="text-error">{{
        form.errors.value.school_name
      }}</small>
    </label>
  </div>
</template>

<script setup lang="ts">
import UiInput from '@/components/ui/UiInput'
import type { UseFormReturn } from '@/composables/useForm'
import type { RegisterFormValues } from '../../types'

const form = defineModel<UseFormReturn<RegisterFormValues>>('form', { required: true })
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
</style>
