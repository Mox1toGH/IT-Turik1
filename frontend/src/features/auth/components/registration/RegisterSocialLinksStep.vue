<template>
  <div class="register-fields">
    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Discord</span>
        <small class="form-hint">Enter your Discord username so your team can reach you.</small>
      </div>
      <ui-input
        v-model="form.fields.value.contact_discord"
        placeholder="username"
        :is-invalid="!!form.errors.value.contact_discord"
        @blur="form.validateField('contact_discord')"
      />
      <small v-if="form.errors.value.contact_discord" class="text-error">{{
        form.errors.value.contact_discord
      }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Telegram</span>
        <small class="form-hint">Enter your Telegram username, including @ if you prefer.</small>
      </div>
      <ui-input
        v-model="form.fields.value.contact_telegram"
        placeholder="@username"
        :is-invalid="!!form.errors.value.contact_telegram"
        @blur="form.validateField('contact_telegram')"
      />
      <small v-if="form.errors.value.contact_telegram" class="text-error">{{
        form.errors.value.contact_telegram
      }}</small>
    </label>
    <small
      v-if="form.errors.value.contact_discord || form.errors.value.contact_telegram"
      class="form-hint"
    >
      At least one contact method is required.
    </small>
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
