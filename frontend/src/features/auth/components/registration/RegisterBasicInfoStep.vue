<template>
  <div class="register-fields">
    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Username</span>
        <small class="form-hint">This is your unique name for signing in and being found.</small>
      </div>
      <ui-input
        v-model="form.fields.value.username"
        autocomplete="username"
        placeholder="johndoe"
        required
        :is-invalid="!!form.errors.value.username"
        @blur="form.validateField('username')"
      />
      <small v-if="form.errors.value.username" class="text-error">{{
        form.errors.value.username
      }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Email</span>
        <small class="form-hint">We’ll send your account activation link to this address.</small>
      </div>
      <ui-input
        v-model="form.fields.value.email"
        autocomplete="email"
        placeholder="name@mail.com"
        required
        :is-invalid="!!form.errors.value.email"
        @blur="form.validateField('email')"
      />
      <small v-if="form.errors.value.email" class="text-error">{{ form.errors.value.email }}</small>
    </label>

    <label class="form-item">
      <div class="form-field-heading">
        <span class="form-label">Password</span>
        <small class="form-hint">
          Use at least 8 characters with uppercase, lowercase, a number, and a symbol.
        </small>
      </div>
      <ui-password-field
        v-model="form.fields.value.password"
        autocomplete="new-password"
        placeholder="********"
        required
        :is-invalid="!!form.errors.value.password"
        @blur="form.validateField('password')"
      />
      <small v-if="form.errors.value.password" class="text-error">{{
        form.errors.value.password
      }}</small>
    </label>
  </div>
</template>

<script setup lang="ts">
import UiInput from '@/components/ui/UiInput'
import UiPasswordField from '@/components/ui/UiPasswordField'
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
